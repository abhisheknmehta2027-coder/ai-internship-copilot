# AI Internship Copilot

## Project Overview
An intelligent, decoupled resume evaluation and interview preparation platform designed to bridge the gap between rigid ATS parsers and actionable candidate feedback. The system dynamically analyzes applicant resumes against specific Job Descriptions (JDs) to provide deterministic scoring, exhaustive skill gap detection, and targeted learning roadmaps.

## Problem Statement
1. Standard Applicant Tracking Systems (ATS) rely heavily on exact keyword matching, frequently resulting in false negatives (e.g., rejecting a candidate who wrote "Python Programming" instead of "Python").
2. Standard LLM extractions suffer from truncation bias (laziness), often summarizing data instead of extracting exhaustive lists of technical requirements from dense PDFs.
3. Applicants lack accessible, deterministic, and role-specific feedback to understand why their profile might not align with a given job description.

## Engineering Solution
The AI Internship Copilot implements a hybrid architecture to solve these issues:
* **LLM for Reasoning, Python for Math:** Instead of relying on LLMs for exact keyword matching, the system uses LangChain and strict Pydantic schemas to extract raw data. A custom Python deterministic scoring engine then handles the actual array intersections.
* **Bi-Directional Fuzzy Matching:** Replaced native strict equality (`==`) with a custom regex-based fuzzy matching pipeline. This normalizes aliases (e.g., "ML" to "Machine Learning") and handles substring containment, eliminating false missing skills.
* **Exhaustive Prompt Architecture:** Prompts are heavily constrained with negative framing ("DO NOT summarize", "DO NOT split compound words") to force the LLM to extract 100% of the technical parameters.

## Tech Stack
* **Frontend:** React.js, Vite, Custom CSS (Glassmorphism UI)
* **Backend:** FastAPI, Python 3.x
* **AI & Orchestration:** Groq API (Llama-3.3-70b-versatile), LangChain, Pydantic
* **Document Processing:** PyPDF2
* **Export Engine:** Native Browser Print API (Client-side rendering to reduce server latency)

## Key Features
* **Decoupled Architecture:** Clean separation of concerns between the React client and FastAPI server.
* **Categorized Weighted Scoring:** Evaluates candidates based on Core Skills (35%), Tools (20%), Preferred Skills (5%), and Recruiter Red Flags, generating a highly realistic "Recruiter Confidence" metric.
* **In-Memory Processing:** Resume PDFs are parsed securely in-memory (`io.BytesIO`) without disk persistence to ensure data privacy.
* **Client-Side PDF Generation:** Utilizes `@media print` CSS rules to format the React UI into a multi-page, professional FPDF-style report without relying on heavy backend PDF libraries.
* **STAR Bullet Enhancer:** Includes a micro-tool to rewrite weak resume bullet points into data-driven STAR format.

## System Architecture
The application follows a modern decoupled MVP architecture:
* **Presentation Layer (React):** Manages application state, handles file drag-and-drop ingestion, and formats output data into an interactive dashboard and printable report.
* **Routing Layer (FastAPI):** Exposes async endpoints (`/api/analyze`) with built-in exception handling and CORS middleware.
* **Data Processing Layer:** The `scoring_engine.py` acts as the source of truth for match calculations, utilizing an internal Canonical Synonym Knowledge Graph.
* **LLM Layer:** LangChain orchestrates interactions with the Groq API, using Pydantic Output Parsers to guarantee structured JSON responses.

## Folder Structure
```text
ai_internship_copilot/
├── frontend/                 # React UI Client
│   ├── src/
│   │   ├── App.jsx           # Main Dashboard & Export Logic
│   │   ├── App.css           # UI Styling & @media print rules
│   │   ├── main.jsx
│   │   └── utils/
│   │       └── api.js        # Axios/Fetch integration with FastAPI
│   ├── package.json
│   └── vite.config.js
├── backend/                  # FastAPI Server
│   ├── main.py               # API Routes & LLM Orchestration
│   ├── utils/
│   │   ├── pdf_parser.py     # In-memory text extraction
│   │   ├── schema.py         # Pydantic structured output models
│   │   └── scoring_engine.py # Fuzzy matching & deterministic math
│   ├── requirements.txt
│   └── .env                  # Groq API Keys & Secrets
└── README.md