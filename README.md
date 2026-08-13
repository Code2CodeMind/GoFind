# Website Opportunity Intelligence Engine

A powerful, automated system for discovering and qualifying website redesign opportunities. Built according to the research specifications in `01_website_opportunity_research.md`, `02_skill_website_evidence_collector.md`, and `03_skill_redesign_opportunity_analyst.md`.

## 🎯 What It Does

This engine helps web design agencies and freelancers find qualified leads by:

1. **Discovering businesses** in your target market (industry + location)
2. **Analyzing their websites** using browser automation (Playwright)
3. **Scoring redesign opportunities** based on evidence-backed criteria
4. **Qualifying commercial viability** to prioritize high-value prospects

## 🏗️ Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   Discovery     │────▶│  Skill 1:       │────▶│  Skill 2:       │
│   (Search API)  │     │  Evidence       │     │  Redesign       │
│                 │     │  Collector      │     │  Analyst        │
└─────────────────┘     └──────────────────┘     └─────────────────┘
                                                        │
                                                        ▼
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│  Dashboard UI   │◀────│  FastAPI         │◀────│  Skill 3:       │
│  (Frontend)     │     │  Backend         │     │  Commercial     │
│                 │     │  + Database      │     │  Qualifier      │
└─────────────────┘     └──────────────────┘     └─────────────────┘
```

## ⚡ Quick Start

### Prerequisites

- Python 3.9+
- Node.js (optional, for frontend development)
- Playwright browsers

### Installation

```bash
# Clone repository
cd /workspace

# Install Python dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium

# Create environment file
cp .env.example .env
# Edit .env with your API keys (optional)

# Run the application
python main.py
```

### Access the Dashboard

Open http://localhost:8000 in your browser.

## 🔧 Configuration

Create a `.env` file to customize settings:

```env
# Application
DEBUG=false
HOST=0.0.0.0
PORT=8000

# Search Provider (duckduckgo, serper, google_custom)
SEARCH_PROVIDER=duckduckgo
SERPER_API_KEY=your_key_here

# AI Provider (openai, anthropic, ollama, local)
AI_ENABLED=true
AI_PROVIDER=openai
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini

# Or use Anthropic
# ANTHROPIC_API_KEY=sk-ant-...
# ANTHROPIC_MODEL=claude-3-haiku-20240307

# Or use Ollama (local)
# AI_PROVIDER=ollama
# OLLAMA_BASE_URL=http://localhost:11434
# OLLAMA_MODEL=llama2

# Playwright
PLAYWRIGHT_HEADLESS=true
PLAYWRIGHT_MAX_WORKERS=5
```

## 📊 Features

### Skill 1: Evidence Collector
- Desktop & mobile viewport testing
- DOM structure analysis
- Technology stack detection
- Performance metrics (Core Web Vitals estimates)
- Accessibility findings
- SEO audit data
- Content freshness signals
- Conversion task testing
- Screenshots

### Skill 2: Redesign Analyst
- Evidence-based scoring (0-100)
- Issue severity classification (Critical/Major/Moderate/Minor)
- Business-context-aware analysis
- Hard gates for major problems
- Recommended scope determination
- Separates redesign need from sales opportunity

### Skill 3: Commercial Qualifier
- Industry-based scoring
- Technology stack evaluation
- Location/market assessment
- Budget signal detection
- Pitch angle recommendations

### Dashboard
- Real-time scan progress (SSE)
- Live console logging
- Results table with scores
- Filterable lead lists
- Export capabilities

## 🎛️ API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/runs` | POST | Start new scan |
| `/api/runs/{id}` | GET | Get run details |
| `/api/runs/{id}/leads` | GET | Get all leads |
| `/api/runs/{id}/sse` | GET | SSE stream |
| `/api/leads/{id}` | GET | Full lead details |
| `/api/dashboard/stats` | GET | Dashboard statistics |
| `/api/runs/stop` | POST | Stop running scan |
| `/api/health` | GET | Health check |

## 📋 Scoring System

### Redesign Need Score

| Score Range | Classification | Meaning |
|-------------|----------------|---------|
| 80-100 | Strong Opportunity | Multiple critical/major issues |
| 65-79 | Good Opportunity | Meaningful problems exist |
| 45-64 | Possible Opportunity | Some weaknesses found |
| 25-44 | Weak Opportunity | Mostly minor issues |
| 0-24 | Do Not Prioritize | Functional & appropriate |

### Hard Gates

- Core business task failure → Minimum score 65
- Mobile navigation unusable → Minimum score 70
- Only cosmetic issues → Maximum score 55

## 🔍 Search Providers

### DuckDuckGo (Default, Free)
No API key required. Good for getting started.

### Serper API
Paid service with better Google results. Get key at https://serper.dev

### Google Custom Search
Requires API key and Custom Search Engine ID.

## 🤖 AI Providers

### OpenAI
Best quality analysis. Requires API key.

### Anthropic Claude
Alternative premium option.

### Ollama (Local)
Free, runs locally. Lower quality but private.

### Rule-Based Fallback
If no AI configured, uses deterministic rules.

## 📁 Project Structure

```
/workspace/
├── main.py                      # FastAPI application
├── requirements.txt             # Python dependencies
├── backend/
│   ├── config.py               # Settings management
│   ├── db/
│   │   ├── database.py         # DB connection
│   │   └── models.py           # SQLAlchemy models
│   ├── api/
│   │   └── schemas.py          # Pydantic schemas
│   ├── discovery/
│   │   └── search.py           # Business discovery
│   └── workers/
│       └── scan_worker.py      # Async worker pool
├── agents/
│   ├── skill_1_collector.py    # Evidence collector
│   └── skill_2_and_3_analysts.py # AI analysts
├── frontend/
│   └── index.html              # Dashboard UI
└── data/
    ├── screenshots/            # Captured screenshots
    ├── exports/                # CSV/JSON exports
    └── leads.db                # SQLite database
```

## 🎯 Usage Example

1. **Start a scan:**
   - Industry: "Dentists"
   - Location: "Texas"
   - Max Results: 50

2. **Watch real-time progress** in the console

3. **Review results:**
   - Sort by redesign score
   - Filter by commercial viability
   - View detailed analysis per lead

4. **Export qualified leads** for outreach

## ⚠️ Important Notes

### What This Is NOT
- ❌ A website critic based on subjective taste
- ❌ A tool that penalizes old technology alone
- ❌ A revenue prediction system
- ❌ A WCAG compliance auditor

### What This IS
- ✅ An evidence collection system
- ✅ A commercial opportunity analyzer
- ✅ A lead qualification tool
- ✅ A reproducible research platform

## 🔒 Security & Ethics

- Respects robots.txt
- No authentication bypass attempts
- Rate-limited requests
- No intrusive security testing
- Public information only

## 📈 Future Enhancements

- [ ] Multi-page scanning
- [ ] Historical tracking
- [ ] Competitor comparison
- [ ] Automated outreach templates
- [ ] CRM integrations
- [ ] Advanced filtering
- [ ] Team collaboration features

## 📄 License

MIT License - See LICENSE file for details.

## 🙏 Credits

Based on research specifications from:
- `01_website_opportunity_research.md`
- `02_skill_website_evidence_collector.md`
- `03_skill_redesign_opportunity_analyst.md`
- `04_agent_prompts.md`

Built with ❤️ for web professionals who want to find clients who truly need their help.
