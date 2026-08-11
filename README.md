# AIVOA — AI-Powered Pharma QMS Complaint Management System

> **AI-Powered Customer Complaint Intake for API & FDF Pharmaceutical Manufacturing**  
> Built with React + Redux Toolkit · FastAPI · LangGraph · Groq · MySQL

---

## What This System Does

AIVOA automates the intake phase of the pharmaceutical Quality Management System (QMS) complaint workflow. When a customer complaint arrives (email, PDF, phone note), instead of manually transcribing 15 structured fields into the QMS, the QA officer pastes/uploads it into the **AIVOA Copilot** — a conversational AI agent built on **LangGraph** that extracts all fields, assesses severity, suggests root causes and CAPA steps, and populates the form in real time.

Crucially, the copilot is not one-shot: after the initial extraction, the officer can send follow-up corrections in plain language ("the batch number is actually BMX240602") and the copilot replies confirming exactly what it changed and updates only those form fields with an animated amber highlight.

**Regulatory context:** Under FDA 21 CFR Part 211.198 and WHO GMP, every complaint must be formally documented with batch traceability, severity, and disposition. This system automates the extraction step while preserving human-in-the-loop review before committing the immutable record to the QMS ledger.

---

## Technology Stack

| Layer | Technology | Why |
|-------|-----------|-----|
| Frontend | React 18 + Redux Toolkit | Component state management with RTK's proven DX |
| Styling | Vanilla CSS (custom design system) | Inter font, glassmorphism, amber highlight animations |
| Backend | FastAPI (Python) | High-performance async API with automatic Swagger docs |
| AI Orchestration | **LangGraph** | Stateful multi-turn agent graph — enables the correction loop |
| Primary LLM | `llama-3.1-8b-instant` (Groq) | Fast structured extraction of 15 form fields |
| Reasoning LLM | `llama-3.3-70b-versatile` (Groq) | Clinical risk assessment, CAPA, root cause analysis |
| Database | **MySQL** (via SQLAlchemy + PyMySQL) | Relational QMS records with batch traceability |
| File Parsing | pypdf + python-docx | Text extraction from PDF/DOCX/TXT/EML |

---

## Prerequisites

- Python 3.11+
- Node.js 18+
- MySQL 8.0+
- A Groq API key → [Get one free at console.groq.com](https://console.groq.com)

---

## Setup & Installation

### Step 1 — Clone and navigate

```powershell
cd "C:\Users\Hitha D S\Music\AIVOA"
```

### Step 2 — Create MySQL database

Open MySQL Workbench or the MySQL CLI:

```sql
CREATE DATABASE aivoa CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### Step 3 — Configure the backend environment

```powershell
cd backend
copy .env.example .env
```

Edit `.env` and fill in:

```env
GROQ_API_KEY=your_actual_groq_api_key_here
DATABASE_URL=mysql+pymysql://root:your_mysql_password@localhost:3306/aivoa
```

> 💡 **Model note:** The assignment specifies `gemma2-9b-it` for extraction. Groq deprecated it in mid-2026, so the backend automatically falls back to `llama-3.1-8b-instant` if the primary model is unavailable — you'll see a warning in the server logs. Both `EXTRACTION_MODEL` and `REASONING_MODEL` are configurable in `.env`.

### Step 4 — Install Python dependencies

```powershell
# From the backend/ directory
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
pip install pypdf   # PDF text extraction (not in requirements to keep optional)
```

### Step 5 — Run the backend

```powershell
# From the backend/ directory, with venv activated
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

The FastAPI server will:
1. Connect to MySQL and auto-create all tables on first start
2. Print "LangGraph complaint processing graph compiled successfully"
3. Be accessible at http://localhost:8000
4. Show API docs at http://localhost:8000/docs

### Step 6 — Seed the database

```powershell
# In a separate terminal, from the backend/ directory, with venv activated
python seed.py
```

This inserts 10 realistic complaints including the two demo scenarios. You'll see:
```
✅ Successfully seeded 10 complaint records.
  • CC-2026-00001 — Apollo Pharmacy — Product Defect - Discoloration — Major
  • CC-2026-00002 — ABC Formulations Ltd. — Foreign Matter Contamination — Critical
  ...
```

### Step 7 — Generate the demo PDF

```powershell
# From the AIVOA root directory (not backend/)
cd ..
python generate_demo_pdf.py
```

This creates `demo_documents/scenario_b_api_contamination.pdf` using reportlab.

### Step 8 — Install and run the frontend

```powershell
# From a new terminal, from the AIVOA root directory
cd frontend
npm install
npm run dev
```

The React app will start at **http://localhost:5173** and proxy API calls to port 8000 automatically.

---

## Running the Demo

### Demo Scenario A — Paste text (pharmacy email complaint)

1. Open http://localhost:5173
2. In the **AIVOA Copilot** panel (right), paste the contents of `demo_documents/scenario_a_pharmacy_complaint.eml`
3. Press Send
4. Watch the form populate: Product = "Amoxicillin Capsules", Batch = "AMX240602", Severity = "Major"
5. **Test the correction loop:** Type: `"ah sorry the batch number is BMX240602 and affected quantity is 48 capsules"`
6. Observe: copilot replies "Got it. I have updated the **Batch / Lot Number** to 'BMX240602' and the **Affected Quantity** to '48 capsules' in the form."
7. Both fields animate with amber highlight on the left panel

### Demo Scenario B — Upload PDF (API contamination)

1. Click the **paperclip icon** in the copilot input
2. Select `demo_documents/scenario_b_api_contamination.pdf`
3. A file card appears in chat, followed by extraction results
4. Check: Complaint Category = "Foreign Matter Contamination", Severity = "Critical"
5. Apply the same correction loop to update batch number or quantity

### History view

- Click **QMS Ledger** in the top navigation
- See all seeded + committed complaints with severity badges and status indicators

---

## LangGraph Pipeline — How It Works

```
START
  │
intake_node          ← Normalise input; detect correction vs new extraction
  │
  ├─[first turn]→ extraction_node   ← llama-3.1-8b: extract 15 form fields
  │                    │
  │               facility_node    ← Classify originating site + NPM
  │                    │
  │                risk_node       ← llama-3.3-70b: severity + risk paragraph
  │                    │
  │               bonus_node       ← root cause, CAPA, summary, risk tier
  │                    │
  └─[correction]→ correction_node  ← Diff new values against current state
                       │           ← Generate confirming reply
                       │
                 completeness_node ← Flag missing fields; build copilot reply
                       │
                      END
```

**State persistence:** `AgentState` is serialised to JSON and stored in the `complaint_sessions` MySQL table between turns. This is how the correction loop works — the graph resumes from the exact same state on every follow-up message.

---

## Project Structure

```
AIVOA/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app entry point
│   │   ├── config.py            # Settings (pydantic-settings)
│   │   ├── database.py          # MySQL engine + session
│   │   ├── models/complaint.py  # SQLAlchemy ORM
│   │   ├── schemas/complaint.py # Pydantic request/response schemas
│   │   ├── routers/
│   │   │   ├── copilot.py       # Chat + file upload endpoints
│   │   │   └── complaints.py    # CRUD + commit endpoints
│   │   ├── agent/
│   │   │   ├── state.py         # LangGraph AgentState TypedDict
│   │   │   ├── graph.py         # StateGraph with conditional edges
│   │   │   └── nodes/           # One file per graph node
│   │   └── services/
│   │       ├── groq_client.py   # Groq API wrapper (2 model tiers)
│   │       ├── file_parser.py   # PDF/DOCX/TXT/EML extraction
│   │       └── duplicate_checker.py
│   ├── seed.py                  # 10 realistic complaint records
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── store/               # Redux store + slices
│   │   ├── api/aivoaApi.js      # Axios API client
│   │   ├── components/          # Form, Copilot, List, Toast
│   │   └── pages/               # MainPage + HistoryPage
│   ├── package.json
│   └── vite.config.js           # Dev proxy to :8000
├── demo_documents/              # Ready-to-use demo files
│   ├── scenario_a_pharmacy_complaint.eml
│   ├── scenario_b_api_contamination.txt
│   ├── scenario_b_api_contamination.pdf  (generated by generate_demo_pdf.py)
│   └── complaint_packaging_defect.eml
├── generate_demo_pdf.py
└── README.md
```

---

## Environment Variables Reference

| Variable | Required | Description |
|----------|----------|-------------|
| `GROQ_API_KEY` | ✅ | Your Groq API key |
| `DATABASE_URL` | ✅ | `mysql+pymysql://user:pass@host:port/dbname` |
| `EXTRACTION_MODEL` | Optional | Default: `llama-3.1-8b-instant` |
| `REASONING_MODEL` | Optional | Default: `llama-3.3-70b-versatile` |
| `FRONTEND_URL` | Optional | Default: `http://localhost:5173` (CORS) |

---

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Health check |
| `POST` | `/api/copilot/message` | Text message / correction turn |
| `POST` | `/api/copilot/upload` | File upload (PDF/DOCX/TXT/EML) |
| `POST` | `/api/complaints/commit` | Commit reviewed complaint to DB |
| `GET` | `/api/complaints` | List all complaints |
| `GET` | `/api/complaints/{id}` | Get complaint by CC-YYYY-NNNNN |
| `PATCH` | `/api/complaints/{id}/status` | Update QA workflow status |

Full interactive docs: http://localhost:8000/docs

---

## Key Design Decisions

1. **LangGraph over a single LLM call:** The graph structure enables the correction loop. Corrections route via a conditional edge directly to `correction_node`, bypassing the full extraction pipeline for speed.

2. **Two model tiers:** Fast 8b model for structured extraction (low latency), 70b reasoning model only where genuinely needed (risk, CAPA). This keeps median response time under 15 seconds.

3. **Session state in MySQL:** Storing `AgentState` in the `complaint_sessions` table (rather than LangGraph's built-in `MemorySaver`) gives full visibility and survives server restarts.

4. **diff_fields for precise highlighting:** The backend returns only the keys changed in the current turn. The frontend uses this to animate exactly those form fields with amber highlight — not a full re-render of all fields.

5. **PyMySQL (not mysqlclient):** Pure-Python driver, no system C libraries needed. Works on Windows without Visual C++ build tools.

6. **Vite proxy:** All `/api/*` calls in the React dev server are proxied to port 8000, so no CORS configuration is needed in development.

---

## Troubleshooting

**"Can't connect to MySQL"** — Verify your `DATABASE_URL` in `.env`. Make sure MySQL is running and the `aivoa` database exists.

**"GROQ_API_KEY not set"** — Ensure `.env` file is in the `backend/` directory (same folder where you run `uvicorn`).

**LangGraph import error** — Make sure you ran `pip install -r requirements.txt` with the venv activated.

**PDF extraction returns empty text** — The file may be image-only (scanned). Use the TXT version of Scenario B instead, or paste the complaint text directly.

**Frontend can't reach backend** — Both services must be running. The Vite proxy only works when `npm run dev` is active and the FastAPI server is on port 8000.

---

## Bonus Features Checklist

- [x] **Completeness Checker** — Flags missing required fields below the form
- [x] **Root Cause Recommendation** — 3 probable root causes (expandable in AI card)
- [x] **Duplicate Detection** — Checks same batch/product and repeat customer
- [x] **CAPA Recommendation** — 4-5 specific CAPA steps (expandable in AI card)
- [x] **Complaint Summary** — Management-level paragraph (expandable in AI card)
- [x] **AI Risk Classification** — Independent risk tier badge in AI Copilot card

---

*Built for the AIVOA Pharma QMS Technical Assignment — August 2026*
