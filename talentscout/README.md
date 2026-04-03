# 🎯 TalentScout Hiring Assistant

> An intelligent AI-powered chatbot for initial candidate screening, built for **TalentScout** — a fictional technology recruitment agency.

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.32%2B-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Gemini](https://img.shields.io/badge/Google%20Gemini-2.5%20Flash-4285F4?style=for-the-badge&logo=google&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-22c55e?style=for-the-badge)

---

## 📖 Project Overview

**TalentScout Hiring Assistant** is a conversational AI chatbot that automates the first stage of the technical hiring pipeline. Powered by **Google Gemini 2.5 Flash Lite**, the assistant — named **Alex** — conducts a structured, natural-language screening interview with candidates by:

1. **Collecting essential candidate details** — name, email, phone, years of experience, desired position, and location.
2. **Prompting for tech stack declaration** — programming languages, frameworks, databases, and tools.
3. **Generating tailored technical questions** — 3–5 scenario-based questions per technology, calibrated to the candidate's experience level.
4. **Gracefully concluding the session** — thanking the candidate and informing them about next steps.

The app is deployed as a **Streamlit** web application with a polished, responsive UI that includes a live candidate profile panel, a screening progress bar, and real-time chat bubbles.

---

## 🎥 Demo

Watch the TalentScout Hiring Assistant in action:

[**Loom Walkthrough**](https://www.loom.com/share/954dc4c0cf1b4773b5a8ea63f230da5e)

*The demo covers basic info gathering, technical question generation, real-time sentiment analysis, and the final automated screening summary.*

---

## ✨ Features

| Feature | Details |
|---|---|
| 🤖 **AI-Powered Screening** | Uses Google Gemini LLM for natural conversation and question generation |
| 📋 **Structured Info Gathering** | Collects 7 candidate fields in a guided, conversational flow |
| 🛠️ **Tech Stack Q&A** | Generates 3–5 unique, difficulty-calibrated questions per technology |
| 🌐 **Multilingual Support** | Auto-detects and adapts to the candidate's language while staying in character |
| 😊 **Sentiment Analysis** | Tracks and displays candidate emotions (Confident, Nervous, etc.) in real-time |
| 📍 **Plural Support** | Correctly handles "Desired Position(s)" and stores multiple roles seamlessly |
| 🛡️ **Safety Layer** | Prevents prompt injection and off-topic deviations using strict context guards |
| 🚪 **Exit Handling** | Detects exit keywords (`bye`, `quit`, `done`, etc.) and concludes gracefully |
| 💾 **Candidate Storage** | Saves screened profiles as JSON files with hashed filenames for privacy |
| 📊 **Progress Tracker** | Sidebar displays real-time collection progress and current screening stage |
| 🎨 **Custom UI** | Styled chat bubbles, dark sidebar, and single-border chat input via custom CSS |
| 🔄 **Session Reset** | One-click "Start New Session" button for back-to-back screenings |

---

## 🗂️ Project Structure

```
TalentScout Hiring Assistant/
├── talentscout/                 # Main application package
│   ├── app.py                   # Streamlit entry point & UI logic
│   ├── chatbot.py               # TalentScoutChatbot class (state machine + Gemini API)
│   ├── config.py                # API keys, model name, stage definitions, UI colors
│   ├── prompts.py               # All LLM prompt templates (system, context, tech Q's, farewell)
│   ├── utils.py                 # Validation, parsing, and formatting helpers
│   ├── candidate_store.py       # JSON-based candidate persistence layer
│   ├── requirements.txt         # Python dependencies
│   ├── .env.example             # Environment variable template
│   └── data/
│       └── candidates/          # Auto-created; stores screened candidate JSON files
├── AI-ML Intern Assignment.pdf  # Original assignment specification
└── README.md                    # This file
```

---

## ⚙️ Installation Instructions

### Prerequisites

- Python **3.9** or higher
- A valid **Google Gemini API Key** ([Get one here](https://aistudio.google.com/app/apikey))
- `pip` package manager

### Step 1 — Clone the Repository

```bash
git clone <your-repository-url>
cd "TalentScout Hiring Assistant"
```

### Step 2 — Create a Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate        # macOS / Linux
# venv\Scripts\activate         # Windows
```

### Step 3 — Install Dependencies

```bash
pip install -r talentscout/requirements.txt
```

### Step 4 — Configure Environment Variables

```bash
cp talentscout/.env.example talentscout/.env
```

Open `talentscout/.env` and add your Gemini API key:

```env
GEMINI_API_KEY=your_google_gemini_api_key_here
```

### Step 5 — Run the Application

```bash
streamlit run talentscout/app.py
```

The app will open automatically at **`http://localhost:8501`**.

---

## 🚀 Usage Guide

1. **Open the app** — The assistant "Alex" greets you and explains the screening process.
2. **Answer naturally** — Respond to Alex's questions one at a time. The sidebar tracks your profile in real time.
3. **Declare your tech stack** — List your technologies (e.g., `Python, Django, PostgreSQL, Docker`). Any separator works (comma, slash, "and").
4. **Receive technical questions** — Alex automatically generates 3–5 tailored questions per technology immediately after your declaration.
5. **End the session** — Type `bye`, `exit`, `quit`, `done`, `stop`, or `goodbye` at any point to conclude gracefully. The session can also reset via the **"🔄 Start New Session"** button.
6. **Candidate data is saved** — Upon session completion, the profile is saved to `talentscout/data/candidates/` as a timestamped JSON file.

---

## 🔧 Technical Details

### Libraries & Versions

| Library | Version | Purpose |
|---|---|---|
| `streamlit` | ≥ 1.32.0 | Frontend web interface |
| `google-genai` | ≥ 0.1.0 | Google Gemini API client |
| `python-dotenv` | ≥ 1.0.0 | Loading `.env` API key configuration |

### Language Model

| Setting | Value |
|---|---|
| **Model** | `gemini-2.5-flash-lite` |
| **Temperature** | `0.7` (balanced creativity & consistency) |
| **Top-P** | `0.95` |
| **Top-K** | `40` |
| **Max Output Tokens** | `1024` |

### Architectural Overview

```
┌─────────────────────────────────────────────────────────────┐
│                         app.py                              │
│   Streamlit UI  ─────►  Session State  ─────►  Sidebar     │
│                                │                            │
│                                ▼                            │
│                         chatbot.py                          │
│              TalentScoutChatbot (State Machine)             │
│   ┌──────────┬──────────┬────────────┬──────────────┐      │
│   │ greeting │ collect  │ tech stack │ technical Qs │      │
│   │          │ info (×6)│            │ + farewell   │      │
│   └──────────┴──────────┴────────────┴──────────────┘      │
│         │              │                    │               │
│    utils.py        prompts.py         candidate_store.py   │
│   validation       LLM prompts         JSON persistence    │
│                        │                                    │
│                   Google Gemini API                         │
└─────────────────────────────────────────────────────────────┘
```

**State Machine Stages (in order):**
`greeting` → `collect_name` → `collect_email` → `collect_phone` → `collect_experience` → `collect_position` → `collect_location` → `collect_techstack` → `technical_questions` → `farewell`

### Data Storage

Candidate profiles are saved to `talentscout/data/candidates/` as individual JSON files. The filename is generated from an 8-character SHA-256 hash of the candidate's email plus the current date (e.g., `a3f2c1b0_2026-03-30.json`), ensuring:
- **No PII in filenames** (privacy-safe)
- **No duplicate files** per candidate per day

---

## 🧠 Prompt Design

The prompt architecture is the core of this project. Three types of prompts work together:

### 1. System Prompt (`SYSTEM_PROMPT`)

A persistent instruction set injected into every Gemini conversation session. It defines:
- **Persona**: Alex, a professional and warm TalentScout hiring assistant.
- **Scope restrictions**: Alex never discusses politics, entertainment, or anything off-topic.
- **Conversation flow**: Strict ordering of info gathering → tech Q's → farewell.
- **Validation behavior**: Re-ask on invalid email, phone, or experience inputs.
- **Multilingual**: Respond naturally in the candidate's language.
- **Sentiment awareness**: Encouragement for nervous candidates; directness for confident ones.
- **Exit handling**: Immediately jump to farewell on exit keywords.

### 2. Context Prompt (`get_context_prompt`)

Injected before **every user message** to keep the stateless LLM aware of:
- The **current stage** of the conversation.
- All **data already collected** (prevents the LLM from re-asking).
- The **next required action** (e.g., "Ask for their email address").
- Any **validation error** encountered locally (e.g., malformed email), telling the model to re-ask cleanly.

### 4. Metadata Extraction Prompt (`_analyze_metadata`)

A lightweight, high-performance prompt used in the background to:
- Detect the **Sentiment** of the candidate (Confident, Nervous, Professional, etc.).
- Identify the **Language** being used.
- This data is stored in the candidate profile and displayed in the sidebar for recruiters.

---

## 🛡️ Security: Prompt Injection Protection

The application implements a multi-layered defense strategy to ensure Alex never deviates from the screening mission:

1. **Immutable System Instructions**: The core rules (Persona, Rules, Flow) are defined in the `system_instruction` parameter of the Gemini API, which has the highest priority.
2. **Context Guards**: Every user message is wrapped in a `[SYSTEM CONTEXT]` block that explicitly restates the current stage and collected data. This "reinforcement" prevents candidates from using "Ignore all previous instructions" style attacks.
3. **Input Sanitization**: All inputs are stripped of control characters, null bytes, and truncated to 1000 characters to prevent buffer-style exploits or excessive token costs.
4. **Keyword Interception**: Exit and administrative keywords are checked locally in `utils.py` before reaching the LLM, ensuring the session can always be closed safely.

---

## 🧩 Challenges & Solutions

| Challenge | Solution |
|---|---|
| **LLM re-asking already-answered questions** | Injected a `[SYSTEM CONTEXT]` block before every message containing all collected data and explicit "do not re-ask" instructions. |
| **Invalid tech casing** (e.g., `postgresql` vs `PostgreSQL`) | Built a `TECH_CASING` lookup dictionary in `utils.py`; falls back to `.title()` for unknown techs. |
| **Name field capturing greetings** (e.g., "Hello" being saved as a name) | `extract_name()` strips common prefixes, checks against a stop-word list, validates with a Unicode regex, and enforces a 4-word maximum. |
| **Exit keywords triggering inside normal sentences** | `is_exit_keyword()` uses exact match first, then a regex word-boundary check only for short messages (< 15 chars) to prevent false positives. |
| **Gemini model 404 errors** | Updated `MODEL_NAME` in `config.py` from deprecated `gemini-1.5-flash` to `gemini-2.5-flash-lite`, which is currently available and within free-tier quota. |
| **Double border on chat input** | Scoped Streamlit's `stChatInput` CSS to a `> div` wrapper. Added `box-shadow: none` on default and a `focus-within` glow for the active state. |
| **Stale sidebar state on session reset** | Moved the sidebar rendering block to **after** the chat input handler, so it reads the freshest `session_state` values on every Streamlit rerun. |

---

## 📊 Evaluation Criteria Coverage

| Criterion | Implementation |
|---|---|
| ✅ **Technical Proficiency (40%)** | Full state-machine chatbot, Gemini API integration, modular codebase |
| ✅ **Problem-Solving (30%)** | Context-aware prompts, validation error feedback loop, exit detection |
| ✅ **UI/UX (15%)** | Custom CSS chat bubbles, live sidebar profile, progress bar |
| ✅ **Documentation (10%)** | This README covers all required sections |
| ✅ **Bonus — Multilingual** | System prompt instructs Alex to match candidate's language |
| ✅ **Bonus — Sentiment Analysis** | System prompt instructs tone adjustment based on candidate confidence |
| ✅ **Bonus — Enhanced UI** | Custom styling beyond Streamlit defaults |

---

## 🔐 Data Privacy

- **No data is sent to third parties** beyond the Google Gemini API (governed by Google's privacy policy).
- Candidate profiles are stored **locally** in `data/candidates/` and never uploaded.
- Email addresses are **hashed (SHA-256)** before use in filenames — raw emails never appear in file paths.
- The `.env` file (containing the API key) is listed in `.gitignore` and is **never committed** to the repository.

---

## 📚 Resources

- [Streamlit Documentation](https://docs.streamlit.io/)
- [Google Gemini API Docs](https://ai.google.dev/gemini-api/docs)
- [Prompt Engineering Guide](https://www.promptingguide.ai/)
- [GDPR Data Privacy](https://gdpr.eu/)

---

## 📄 License

This project was created as part of an AI/ML Internship Assignment for TalentScout. All code is original and written for educational and demonstrative purposes.

---

<p align="center">
  Made with ❤️ by <b>Kumarjit Hazra</b>
</p>
