# System Architecture & Workflow Specification

## 1. High-Level Architecture
The system is a local-first web application. The Python backend acts as the heavy-lifting engine, while the browser-based frontend acts as a control panel and dashboard.

### Tech Stack
- **Backend Framework:** FastAPI (Async Python)
- **Browser Automation:** Playwright (Chromium)
- **Database:** SQLite (Local file `data/leads.db`)
- **Frontend:** Vanilla JS, HTML5, CSS3 (Dark Theme, SSE for real-time logs)
- **AI Engine:** OpenAI API (GPT-4o / GPT-4o-mini for cost-effective structured JSON outputs)

## 2. Directory Structure
```text
project_root/
│
├── main.py                 # FastAPI entry point
├── requirements.txt        # Python dependencies
│
├── backend/
│   ├── api/                # FastAPI routes (start_run, stop_run, get_leads)
│   ├── db/                 # SQLite models and connection logic
│   ├── discovery/          # Search engine integrations & directory filtering
│   └── workers/            # Async task queue management
│
├── agents/
│   ├── skill_1_collector.py  # Playwright evidence gathering
│   ├── skill_2_analyst.py    # Technical UX/Performance AI prompt
│   └── skill_3_qualifier.py  # Commercial viability AI prompt
│
├── frontend/
│   ├── index.html          # Dashboard UI
│   ├── styles.css          # Dark mode CSS
│   └── app.js              # SSE listeners, fetch calls, table rendering
│
└── data/
    ├── leads.db            # SQLite database
    ├── screenshots/        # Saved UI captures
    └── exports/            # CSV/JSON run exports