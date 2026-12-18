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
```

---

## Technology Stack
* **Language:** Python 3.12
* **LLM & Orchestration:** Google Gemini API (`langchain-google-genai`), LangChain
* **Data Validation:** Pydantic
* **Document Parsing:** `pypdf`, `python-docx`
* **Concurrency & Utilities:** `concurrent.futures`, `logging`, `python-dotenv`

---

## Project Structure

```text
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
```

---

## Setup Instructions

1. **Clone the repository:**
   ```bash
   git clone https://github.com/SanjanaDamodarapatruni/ai-complaint-processor
   cd ai-complaint-processor
   ```

2. **Create and activate a virtual environment:**
   * **Windows (Command Prompt / PowerShell):**
     ```bash
     python -m venv venv
     venv\Scripts\activate
     ```
   * **macOS / Linux:**
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables:**
   Copy the example environment file and add your Google Gemini API key:
   * **Windows:** `copy .env.example .env`
   * **macOS / Linux:** `cp .env.example .env`

   Open `.env` and set your `GOOGLE_API_KEY`.

---

## Environment Variables

| Variable | Purpose | Default |
| :--- | :--- | :--- |
| `GOOGLE_API_KEY` | Your Google Gemini API key | **Required** |
| `MODEL_NAME` | Gemini model identifier to use | `gemini-3.5-flash-lite` |
| `TEMPERATURE` | Controls LLM response creativity (`0.0`–`1.0`) | `0.2` |
| `MAX_WORKERS` | Number of complaint files processed concurrently | `2` |

---

## How to Run

1. **(Optional) Generate sample complaint files:**
   *(Skip this step if `data/` already contains your input files.)*
   ```bash
   python scripts/make_sample_data.py
   ```

2. **Run the batch processing pipeline:**
   ```bash
   python main.py
   ```
   Processed results and any file-level error logs are written to `output/final_report.csv`.

---

## Sample Input / Sample Output

### Sample Input (`data/complaint_002.pdf`)
```text
Customer Name: Rahul Mehta
Email: rahul.m@example.com
Phone: +91 99876 54321
Product: Double-door refrigerator

I received my double-door refrigerator with a large dent on the left door and immediately requested a replacement. It has now been 10 days with no contact or update from your team regarding the replacement. If this is not resolved soon, I will be forced to approach the consumer forum.
```

### Sample Extracted JSON (Pydantic Validated)
```json
{
  "customer_name": "Rahul Mehta",
  "email": "rahul.m@example.com",
  "phone_number": "+91 99876 54321",
  "product_or_service": "Double-door refrigerator",
  "complaint_category": "Delivery/Order Issue",
  "is_complaint": "Yes",
  "escalation_required": "Yes",
  "supporting_document_available": "Yes",
  "overall_case_status": "Escalated",
  "issue_description": "The customer received a double-door refrigerator with a large dent on the left door and requested a replacement. After 10 days of no contact regarding the replacement, the customer threatened to approach the consumer forum.",
  "resolution_provided": "None provided yet.",
  "recommended_next_action": "Follow up with the customer immediately to arrange the refrigerator replacement."
}
```

### Sample Generated Customer Email
> **Subject:** Update on your Double-door refrigerator replacement request
>
> Dear Rahul Mehta,
>
> Thank you for reaching out, and please accept our sincere apologies for the condition in which your double-door refrigerator arrived, as well as the 10-day delay in following up on your replacement request.
>
> We have escalated your case to our priority resolution team and are arranging your replacement immediately. A specialist will contact you shortly at `+91 99876 54321` to confirm the delivery schedule.
>
> Best regards,  
> Customer Support Team

### Sample Internal Manager Summary
> **Escalation Alert — Rahul Mehta (`complaint_002.pdf`)**  
> **Product:** Double-door refrigerator | **Category:** Delivery/Order Issue | **Status:** Escalated  
> Customer received a unit with a dented left door and has waited 10 days without follow-up on a replacement request. Customer has threatened consumer forum action. Immediate outreach required to schedule replacement delivery.

---

## Key Design Decisions
* **Modular Prompting (3 Small Calls vs. 1 Large Call).** Splitting extraction, customer reply, and internal briefing into separate LLM calls makes prompts simpler, improves accuracy, and simplifies debugging.
* **Sequential Extraction, Parallel Generation.** Structured data is extracted and validated first so that both the customer email and internal summary run concurrently using verified facts.
* **Strict Schema Enforcement.** Using Pydantic `Literal` types constrains categorical fields (e.g., `Yes`/`No`, fixed complaint categories, and case statuses) so downstream CSV reporting stays clean and uniform.
* **Anti-Hallucination Guardrails.** System prompts instruct the model to rely strictly on the source text and output `"Not provided"` when fields (such as a missing phone number or email) are absent.
* **Fault-Tolerant Batch Execution.** Unsupported files (e.g., `.csv`) are skipped with a warning, and corrupted files (e.g., `corrupted_007.pdf`) are caught and recorded as `Failed` in the final report without stopping the rest of the batch.

---

## Limitations
* **No OCR Support.** Scanned, image-only PDFs cannot be parsed; PDFs must contain selectable text.
* **API Rate Limits.** Running high `MAX_WORKERS` concurrency on free-tier Gemini API keys may trigger rate-limit errors and slow down large batches.
* **Model Sampling Constraints.** Certain lightweight models (such as `gemini-3.5-flash-lite`) ignore custom `TEMPERATURE` values and use fixed sampling defaults.
* **Human-in-the-Loop Required.** LLM-generated replies and classifications can still contain occasional errors and should be reviewed by a support agent before sending to customers.
