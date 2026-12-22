# ANVESHAK AI

**Multilingual AI-powered misinformation investigation platform.**  
*Understand the message. Investigate the claim. Discover the truth.*

Built from the ANVESHAK AI PRD v1.0 & TRD v1.0 using:
- **Frontend:** Next.js 15, React, TypeScript, Tailwind CSS, shadcn/ui patterns
- **Backend:** Python, FastAPI, Pydantic, Uvicorn
- **Orchestration:** LangGraph (10-node workflow with parallel linguistic analysis)
- **LLM Provider:** Groq API (configurable model via `GROQ_MODEL`)
- **Research & Extraction:** Tavily Search API, Trafilatura, BeautifulSoup, SSRF-guarded `httpx`
- **Database:** Supabase PostgreSQL (via SQLAlchemy 2.0, with automatic local SQLite fallback)

See [decisions.md](decisions.md) for the complete log of architecture and implementation decisions.

---

## Project Structure

```text
ANVESHAK-AI/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── api/routes/         # investigation.py, health.py
│   │   ├── agents/             # message_interpreter, linguistic_analyzer, statement_extractor,
│   │   │                       # attribution_verifier, research_agent, evidence_evaluator, verdict_generator
│   │   ├── graph/              # state.py, nodes.py, workflow.py (LangGraph)
│   │   ├── services/           # groq_service, search_service, article_service, citation_service
│   │   ├── schemas/            # Pydantic validation models
│   │   ├── database/           # connection.py, models.py (4 TRD tables)
│   │   └── core/               # config.py, prompts.py
│   ├── supabase_schema.sql     # Optional manual SQL script for Supabase SQL Editor
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── app/
│   │   ├── layout.tsx
│   │   ├── page.tsx
│   │   └── investigation/[id]/page.tsx
│   ├── components/             # TRD Section 8 components + ui/ primitives
│   ├── lib/                    # api.ts, types.ts, utils.ts
│   └── .env.example
├── decisions.md
└── README.md
```

---

## Required Keys & Where to Put Them

### 1. Backend secrets → `backend/.env`
Copy `backend/.env.example` to `backend/.env`:
```powershell
Copy-Item backend\.env.example backend\.env
```

Fill in:
1. **`GROQ_API_KEY`** *(Required)*
   - Go to **https://console.groq.com/keys** → sign in → **Create API Key** → copy it.
   - Paste into `backend/.env`: `GROQ_API_KEY=gsk_...`
2. **`GROQ_MODEL`** *(Optional — default: `llama-3.3-70b-versatile`)*
   - Test with English, Kannada, and Hindi samples and swap anytime without changing code.
   - Model list: **https://console.groq.com/docs/models**
3. **`TAVILY_API_KEY`** *(Required for live factual & attribution verification)*
   - Go to **https://app.tavily.com** → sign in → copy your API key (`tvly-...`).
   - Paste into `backend/.env`: `TAVILY_API_KEY=tvly-...`
4. **`DATABASE_URL`** *(Optional locally — recommended for deployment)*
   - Locally, leaving `DATABASE_URL=` blank automatically uses a local SQLite database (`backend/anveshak.db`).
   - For **Supabase PostgreSQL**: create a project at **https://supabase.com**, open **Settings → Database → Connection string → URI**, copy it (using the Session/Transaction Pooler URI), and set:
     ```env
     DATABASE_URL=postgresql+psycopg://postgres.<project-ref>:<password>@aws-0-<region>.pooler.supabase.com:6543/postgres
     ```
   - Tables are auto-created on startup, or you can run `backend/supabase_schema.sql` in Supabase SQL Editor.

### 2. Frontend config → `frontend/.env.local`
Copy `frontend/.env.example` to `frontend/.env.local`:
```powershell
Copy-Item frontend\.env.example frontend\.env.local
```
Default is already `NEXT_PUBLIC_API_URL=http://localhost:8000`.

---

## Running Locally

### Backend
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
- API Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/api/v1/health

### Frontend
```powershell
cd frontend
npm install
npm run dev
```
- App: http://localhost:3000

---

## API Endpoints (TRD Section 9)
- `POST /api/v1/investigations` — Submit `{ "message": "...", "report_language": "en" | "kn" | "hi" }`
- `GET /api/v1/investigations/{id}` — Poll status & retrieve structured report
- `GET /api/v1/health` — Backend health & non-secret configuration status
