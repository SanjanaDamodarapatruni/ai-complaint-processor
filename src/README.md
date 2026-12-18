# AI Customer Complaint & Case Processing System

## Problem Statement
Support teams receive customer complaints in various formats, including PDFs, Word documents, and plain text files. Manually reading each document, populating tracking sheets, drafting customer replies, and briefing managers is slow, repetitive, and prone to inconsistency.

## Solution Overview
This project is an automated Python batch-processing workflow that scans a `data/` directory, skips unsupported files, extracts text from `.txt`, `.pdf`, and `.docx` documents, and uses the **Google Gemini API** (via LangChain) to process each case:
1. **Structured Extraction:** Extracts 13 structured case attributes validated against strict **Pydantic** schemas.
2. **Parallel Generation:** Simultaneously drafts a tailored customer response email and a concise internal manager summary using `concurrent.futures`.
3. **Consolidated Reporting:** Compiles all extracted fields, generated drafts, and processing statuses into a single CSV report (`output/final_report.csv`).

---

## Architecture

```mermaid
flowchart TD
    A[Input Documents<br>data/*.txt, *.pdf, *.docx] --> B[Document Loader<br>src/loaders.py]
    B --> C[LLM Step 1: Structured Extraction<br>Gemini + Pydantic Schema]
    C --> D{Parallel Generation<br>src/workflow.py}
    D --> E[LLM Step 2a: Customer Email Draft]
    D --> F[LLM Step 2b: Internal Manager Summary]
    E --> G[CSV Report Writer]
    F --> G
    G --> H[output/final_report.csv]


Technology Stack

• Language: Python 3.12
• LLM & Orchestration: Google Gemini API (langchain-google-genai), LangChain
• Data Validation: Pydantic
• Document Parsing: pypdf, python-docx
• Concurrency & Utilities: concurrent.futures, logging, python-dotenv

Project Structure

complaint-processor/
├── data/                       # Input complaint files (.txt, .pdf, .docx)
├── output/                     # Generated reports (final_report.csv)
├── scripts/
│   └── make_sample_data.py     # Script to generate sample test complaints
├── src/
│   ├── config.py               # Environment variable loading & settings
│   ├── loaders.py              # File discovery & text extraction (PDF/DOCX/TXT)
│   ├── schemas.py              # Pydantic models & Literal constraints
│   ├── prompts.py              # Anti-hallucination & generation prompt templates
│   └── workflow.py             # Batch orchestration & parallel LLM execution
├── .env.example                # Template for environment variables
├── .gitignore                  # Ignored files (venv, .env, output/)
├── main.py                     # Main batch pipeline entry point
├── requirements.txt            # Python dependencies
└── README.md                   # Project documentation

Set up Instructions
1.clone the repository