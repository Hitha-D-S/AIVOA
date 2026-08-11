"""
routers/copilot.py — FastAPI endpoints for the AIVOA Copilot chat panel.

Endpoints:
  POST /api/copilot/message — text message (paste flow)
  POST /api/copilot/upload  — multipart file upload flow

Session management: Each browser session gets a UUID session_id returned
on the first call. Subsequent calls include this session_id so the backend
can retrieve the persisted AgentState and run the correction loop correctly.

State persistence: AgentState is serialised to JSON and stored in the
complaint_sessions DB table between turns. This is simpler than LangGraph's
built-in checkpointing for our use case and gives us full visibility into
what's stored.

File size limit: 10MB enforced by FastAPI's file size validation.
"""
import json
import uuid
import logging
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.complaint import ComplaintSession
from app.schemas.complaint import CopilotMessageRequest, CopilotResponse, ComplaintFormData
from app.agent.graph import complaint_graph
from app.agent.state import AgentState
from app.services.file_parser import extract_text_from_bytes
from app.services.duplicate_checker import check_for_duplicates
from langchain_core.messages import HumanMessage

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/copilot", tags=["copilot"])

MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024  # 10MB


def _load_session_state(session_id: str, db: Session) -> dict:
    """Load existing AgentState from DB, or return empty initial state."""
    record = db.query(ComplaintSession).filter(
        ComplaintSession.session_id == session_id
    ).first()
    if record and record.state_json:
        try:
            return json.loads(record.state_json)
        except json.JSONDecodeError:
            logger.warning(f"Corrupt session state for {session_id}, starting fresh")
    return {}


def _save_session_state(session_id: str, state: dict, db: Session):
    """Persist AgentState JSON to DB. Upsert pattern."""
    # Convert non-serialisable objects (LangChain messages) to dicts
    serialisable_state = {
        k: v for k, v in state.items()
        if k not in ("messages",)  # messages are rebuilt each turn from DB history
    }
    serialisable_state["messages_history"] = [
        {"type": m.type, "content": m.content}
        for m in state.get("messages", [])
        if hasattr(m, "type") and hasattr(m, "content")
    ]

    state_json = json.dumps(serialisable_state, default=str)

    record = db.query(ComplaintSession).filter(
        ComplaintSession.session_id == session_id
    ).first()
    if record:
        record.state_json = state_json
    else:
        record = ComplaintSession(session_id=session_id, state_json=state_json)
        db.add(record)
    db.commit()


def _run_graph(
    session_id: str,
    raw_input: str,
    db: Session,
    input_source: str = "text",
    filename: str | None = None,
) -> dict:
    """
    Core logic: load session state, run LangGraph, save updated state, return result.
    This is called by both the text and file upload endpoints.
    """
    # Load existing session state (empty on first turn)
    existing_state = _load_session_state(session_id, db)
    turn_number = existing_state.get("turn_number", 0) + 1

    # Reconstruct message history for the graph
    messages_history = existing_state.pop("messages_history", [])
    prior_messages = [
        HumanMessage(content=m["content"])
        for m in messages_history
        if m.get("type") == "human"
    ]

    # Build the initial state for this turn
    initial_state: AgentState = {
        **existing_state,
        "messages": prior_messages,
        "raw_input": raw_input,
        "turn_number": turn_number,
        "is_correction": False,  # intake_node will determine this
        "input_source": input_source,
        "filename": filename,
        "diff_fields": {},
        "copilot_reply": "",
    }

    # Run the LangGraph pipeline
    result = complaint_graph.invoke(initial_state)

    # Run duplicate check if we have enough data
    extracted = result.get("extracted_fields", {})
    duplicate_warning = check_for_duplicates(
        db=db,
        batch_lot_number=extracted.get("batch_lot_number"),
        product_name=extracted.get("product_name"),
        customer_name=extracted.get("customer_name"),
        complaint_category=extracted.get("complaint_category"),
    )
    result["duplicate_warning"] = duplicate_warning

    # Persist updated state
    _save_session_state(session_id, result, db)

    return result


@router.post("/message", response_model=CopilotResponse)
async def process_message(
    request: CopilotMessageRequest,
    db: Session = Depends(get_db),
):
    """
    Process a text message (complaint paste or correction).
    Returns populated form data + copilot reply.
    """
    session_id = request.session_id or str(uuid.uuid4())

    try:
        result = _run_graph(
            session_id=session_id,
            raw_input=request.message,
            db=db,
            input_source="text",
        )
    except Exception as e:
        logger.error(f"Copilot message processing failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

    extracted = result.get("extracted_fields", {})
    return CopilotResponse(
        session_id=session_id,
        reply=result.get("copilot_reply", "Processing complete."),
        form_data=ComplaintFormData(**extracted),
        diff_fields=result.get("diff_fields", {}),
        missing_fields=result.get("missing_fields", []),
        root_cause_suggestions=result.get("root_cause_suggestions", []),
        capa_recommendations=result.get("capa_recommendations", []),
        complaint_summary=result.get("complaint_summary"),
        ai_risk_tier=result.get("ai_risk_tier"),
        duplicate_warning=result.get("duplicate_warning"),
    )


@router.post("/upload", response_model=CopilotResponse)
async def upload_file(
    session_id: str | None = Form(default=None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """
    Handle file upload (PDF, DOCX, TXT, EML).
    Extracts text, runs through LangGraph pipeline, returns form + reply.
    """
    # Validate file size
    content = await file.read()
    if len(content) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Maximum allowed size is 10MB."
        )

    # Validate file extension
    allowed_exts = {".pdf", ".docx", ".txt", ".eml"}
    filename = file.filename or "document"
    ext = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in allowed_exts:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported file type '{ext}'. Allowed: PDF, DOCX, TXT, EML"
        )

    # Extract text from file
    try:
        raw_text = extract_text_from_bytes(content, filename)
    except Exception as e:
        raise HTTPException(
            status_code=422,
            detail=f"Failed to extract text from file: {str(e)}"
        )

    if not raw_text.strip():
        raise HTTPException(
            status_code=422,
            detail="No extractable text found in the uploaded file. "
                   "Image-only PDFs are not supported — please paste the complaint text."
        )

    sid = session_id or str(uuid.uuid4())
    input_source = ext.lstrip(".")

    try:
        result = _run_graph(
            session_id=sid,
            raw_input=raw_text,
            db=db,
            input_source=input_source,
            filename=filename,
        )
    except Exception as e:
        logger.error(f"File upload processing failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

    extracted = result.get("extracted_fields", {})
    return CopilotResponse(
        session_id=sid,
        reply=result.get("copilot_reply", "File processed successfully."),
        form_data=ComplaintFormData(**extracted),
        diff_fields=result.get("diff_fields", {}),
        missing_fields=result.get("missing_fields", []),
        root_cause_suggestions=result.get("root_cause_suggestions", []),
        capa_recommendations=result.get("capa_recommendations", []),
        complaint_summary=result.get("complaint_summary"),
        ai_risk_tier=result.get("ai_risk_tier"),
        duplicate_warning=result.get("duplicate_warning"),
    )
