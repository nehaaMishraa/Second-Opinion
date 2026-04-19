# 🩺 Second Opinion AI

> An AI-powered medical decision support web application that helps patients critically evaluate doctor recommendations, explore modern treatment alternatives and ask follow-up questions — all powered by Google Gemini 2.5 Flash.

---

## ⚠️ Disclaimer

This application is an **experimental tool** and does **not** provide certified medical advice, diagnosis, or treatment. Always consult your physician or a qualified healthcare provider before making any medical decisions.

---

## 📌 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Environment Variables](#environment-variables)
- [How It Works](#how-it-works)
- [Screenshots](#screenshots)
- [Future Improvements](#future-improvements)
- [Author](#author)

---

## 📖 Overview

When facing a complex medical diagnosis or a major surgical decision, getting a second opinion can be life-changing. Most people either don't know how to seek one or can't afford to visit another specialist.

**Second Opinion AI** solves this by letting users:
- Describe their medical history and current doctor recommendation
- Upload actual PDF reports (lab results, imaging summaries, doctor notes)
- Receive a structured, adversarial AI analysis that identifies risks, suggests alternatives, and frames smart questions to ask their doctor
- Continue the conversation with context-aware follow-up chat

---

## ✨ Features

- **🔐 Secure Authentication** — User registration and login with PBKDF2-hashed passwords via Werkzeug and session management via Flask-Login
- **📄 PDF Report Ingestion** — Upload medical PDFs (lab reports, imaging summaries) which are parsed using PyMuPDF and fed directly into the AI prompt as clinical context
- **🤖 Adversarial AI Analysis** — Powered by Google Gemini 2.5 Flash, the AI is explicitly prompted to identify risks, challenge assumptions, and surface modern treatment alternatives with pros and cons
- **💬 Persistent Follow-up Chat** — Each case has its own chat thread stored in SQLite. Users can ask follow-up questions and the AI responds with full case context
- **🖨️ Export / Print Report** — One-click print-to-PDF of the AI report using browser print API with a clean print stylesheet
- **📂 Case Dashboard** — All submitted cases are stored per user and accessible from a personal dashboard
- **📱 Responsive UI** — Clean, accessible design built with HTML5, CSS3, and custom properties (CSS variables)

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend Framework | Flask (Python) |
| AI Model | Google Gemini 2.5 Flash (`gemini-2.5-flash`) |
| PDF Parsing | PyMuPDF (`fitz`) |
| Markdown Rendering | markdown2 |
| Database ORM | SQLAlchemy |
| Database | SQLite |
| Authentication | Flask-Login, Werkzeug (PBKDF2) |
| Frontend | HTML5, CSS3, JavaScript, Jinja2 Templates |
| Icons | Font Awesome 6 |
| Fonts | Google Fonts (Inter) |

---

## 📁 Project Structure

```
second-opinion-ai/
│
├── app.py                  # Main Flask application, all routes defined here
├── models.py               # SQLAlchemy models: User, MedicalCase, CaseMessage
├── analysis.py             # Gemini AI integration: initial analysis + follow-up chat
│
├── templates/
│   ├── base.html           # Base layout with navbar, flash messages, footer
│   ├── index.html          # Landing page with hero section and how-it-works
│   ├── login.html          # Login form
│   ├── register.html       # Registration form
│   ├── dashboard.html      # User's case dashboard (card grid)
│   ├── new_case.html       # New case submission form with PDF upload
│   └── view_case.html      # Full AI report view with follow-up chat
│
├── static/
│   └── css/
│       └── style.css       # All styles including chat UI and print styles
│
├── uploads/                # Temporary folder for PDF uploads (auto-created, auto-cleared)
├── instance/
│   └── database.db         # SQLite database (auto-created on first run)
│
├── .env                    # Environment variables (not committed)
├── requirements.txt        # Python dependencies
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.9+
- A Google Gemini API key (free tier available at [Google AI Studio](https://aistudio.google.com/))

### Installation

**1. Clone the repository**
```bash
git clone https://github.com/nehaaMishraa/second-opinion-ai.git
cd second-opinion-ai
```

**2. Create and activate a virtual environment**
```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Set up environment variables**

Create a `.env` file in the root directory:
```env
GEMINI_API_KEY=your_google_gemini_api_key_here
SECRET_KEY=your_random_secret_key_here
```

**5. Run the application**
```bash
python app.py
```

The app will be available at `http://127.0.0.1:5000`

> On first run, SQLAlchemy will automatically create the `database.db` file and all required tables.

---

## 🔑 Environment Variables

| Variable | Description | Required |
|---|---|---|
| `GEMINI_API_KEY` | Your Google Gemini API key from AI Studio | ✅ Yes |
| `SECRET_KEY` | A random secret string for Flask session signing | ✅ Yes |

---

## ⚙️ How It Works

### 1. Case Submission
The user fills out a form with:
- **Case Title** — A short label for the case (e.g., "Grandmother's Spinal Surgery")
- **Historical Context** — Past diagnoses, treatments, or medical history
- **Current Recommendation** — What the doctor is currently suggesting
- **Patient Preferences** *(optional)* — Desired alternatives (e.g., non-invasive options)
- **PDF Upload** *(optional)* — Any medical report in PDF format

### 2. PDF Parsing
If a PDF is uploaded, `PyMuPDF (fitz)` extracts raw text page-by-page. This text is appended to the AI prompt as a structured `--- EXTRACTED MEDICAL PDF REPORT ---` block, giving the model actual clinical data to reason over.

### 3. AI Analysis
`analysis.py` sends a structured prompt to `gemini-2.5-flash` with a clearly defined role:

The prompt instructs the model to produce:
1. **Adversarial Risk Review** — 3 specific technical risks of the current recommendation
2. **Alternative Options** — 3–4 viable treatments with Pros and Cons
3. **Then vs Now Summary** — Historical context compared to 2026 medical standards
4. **Smart Doctor Questions** — 3 tough, specific questions for the patient to ask

The response is converted from Markdown to HTML using `markdown2` and stored in the database.

### 4. Follow-up Chat
After reading the report, users can ask follow-up questions. Each question and AI response is stored as a `CaseMessage` in SQLite, linked to the case. The full conversation history is passed back to Gemini on each turn so the AI maintains context across the entire session.

---

## 🔮 Future Improvements

- [ ] Add support for image uploads (X-rays, MRI scans) using Gemini's vision capabilities
- [ ] Integrate a real medical knowledge base (PubMed API) for citation-backed responses
- [ ] Add a doctor verification layer for professional use
- [ ] Export full chat + report as a formatted PDF
- [ ] Email/OTP based authentication for stronger security
- [ ] Deploy to production with PostgreSQL instead of SQLite

---

## 👩‍💻 Author

**Neha Mishra**
