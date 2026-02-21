# 🤖 LinkedIn Profile Optimizer — AI Agent

An AI-powered multi-agent system built with **LangGraph** that analyzes and optimizes LinkedIn profiles for maximum recruiter visibility and ATS compatibility.

![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green?logo=fastapi)
![LangGraph](https://img.shields.io/badge/LangGraph-Multi--Agent-purple)
![Gemini](https://img.shields.io/badge/Google_Gemini-2.0_Flash-orange?logo=google)

---

## 🏗️ Architecture

The system uses a **LangGraph StateGraph** to orchestrate 5 specialized AI agents in a sequential pipeline:

```mermaid
graph LR
    A[📊 Profile Analyzer] --> B[🎯 Headline Optimizer]
    B --> C[✍️ Summary Rewriter]
    C --> D[💼 Experience Enhancer]
    D --> E[🔑 Skills Optimizer]
    E --> F[📋 Result Compiler]
    F --> G[✅ Optimization Report]
    
    style A fill:#0077b5,color:#fff
    style B fill:#8b5cf6,color:#fff
    style C fill:#ec4899,color:#fff
    style D fill:#f59e0b,color:#fff
    style E fill:#10b981,color:#fff
    style F fill:#0077b5,color:#fff
    style G fill:#10b981,color:#fff
```

### Agent Pipeline

| # | Agent | Purpose |
|---|-------|---------|
| 1 | **Profile Analyzer** | Scores profile across 5 dimensions (headline, summary, experience, skills, ATS) |
| 2 | **Headline Optimizer** | Generates 3 keyword-rich headline variants optimized for recruiter search |
| 3 | **Summary Rewriter** | Transforms About section into compelling narrative with strategic keywords |
| 4 | **Experience Enhancer** | Upgrades bullet points with STAR method, action verbs, quantified impact |
| 5 | **Skills Optimizer** | Analyzes skills vs target role requirements, suggests adds/removes |
| 🔍 | **Job Matcher** | Compares profile against job descriptions, identifies keyword gaps |

---

## ✨ Features

- **Multi-Agent AI Pipeline** — LangGraph orchestrates 5 specialized agents
- **Profile Scoring** — 0-100 score across headline, summary, experience, skills, ATS
- **Headline Generation** — 3 optimized headline variants with explanations
- **Summary Rewriting** — Compelling narrative with keyword integration
- **Experience Enhancement** — STAR method, action verbs, quantified impact metrics
- **Skills Analysis** — Add/remove recommendations based on target role
- **ATS Job Matching** — Compare profile against job descriptions
- **Premium Web UI** — Dark-mode glassmorphism interface with animated scores
- **Copy to Clipboard** — One-click copy for each optimized section

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Google API Key ([Get one here](https://aistudio.google.com/apikey))

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/nanda1045/LinkedIN_Optimizer.git
cd LinkedIN_Optimizer
```

2. **Set up Python environment**
```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

3. **Configure environment**
```bash
cp .env.example .env
# Edit .env and add your GOOGLE_API_KEY
```

4. **Run the server**
```bash
uvicorn app.main:app --reload --port 8000
```

5. **Open the app**
Navigate to `http://localhost:8000` in your browser.

---

## 📁 Project Structure

```
LinkedIN_Optimizer/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entrypoint
│   │   ├── config.py            # Settings & env config
│   │   ├── models/
│   │   │   └── profile.py       # Pydantic data models
│   │   ├── agents/
│   │   │   ├── analyzer.py      # Profile Analyzer Agent
│   │   │   ├── headline.py      # Headline Optimizer Agent
│   │   │   ├── summary.py       # Summary Rewriter Agent
│   │   │   ├── experience.py    # Experience Enhancer Agent
│   │   │   ├── skills.py        # Skills Optimizer Agent
│   │   │   └── orchestrator.py  # LangGraph Agent Pipeline
│   │   ├── services/
│   │   │   └── job_matcher.py   # Job Description Matcher
│   │   └── routes/
│   │       └── optimize.py      # API endpoints
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── index.html               # Web UI
│   ├── styles.css               # Premium dark theme
│   └── app.js                   # Frontend logic
├── .gitignore
└── README.md
```

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/optimize` | Full multi-agent profile optimization |
| `POST` | `/api/analyze` | Quick profile scoring only |
| `POST` | `/api/match-job` | Job description keyword matching |
| `GET` | `/api/health` | Health check |

### Example Request
```bash
curl -X POST http://localhost:8000/api/optimize \
  -H "Content-Type: application/json" \
  -d '{
    "profile": {
      "headline": "Software Developer",
      "summary": "I am a developer with experience in Python and JavaScript.",
      "experiences": [{
        "title": "Software Developer",
        "company": "TechCorp",
        "duration": "2022 - Present",
        "description": "Worked on web applications"
      }],
      "skills": ["Python", "JavaScript", "React"],
      "target_role": "Senior Software Engineer",
      "industry": "Technology"
    }
  }'
```

---

## 🛠️ Tech Stack

- **Backend**: FastAPI + Python 3.11
- **AI Framework**: LangGraph (Multi-Agent Orchestration)
- **LLM**: Google Gemini 2.0 Flash
- **Data Validation**: Pydantic v2
- **Frontend**: HTML5 + CSS3 + Vanilla JavaScript
- **Design**: Glassmorphism dark theme with LinkedIn brand colors

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.
