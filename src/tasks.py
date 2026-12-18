"""The three AI tasks: extraction, customer email and case summary."""
from pydantic import BaseModel

from src.llm import get_llm
from src.prompts import EMAIL_PROMPT, EXTRACTION_PROMPT, SUMMARY_PROMPT
from src.schemas import CaseExtraction, CaseSummary, CustomerEmail


def _run_structured(prompt, schema: type[BaseModel], inputs: dict) -> BaseModel:
    """Run a prompt and return a validated Pydantic object."""
    chain = prompt | get_llm().with_structured_output(schema)
    result = chain.invoke(inputs)
    if result is None:
        raise ValueError(f"LLM did not return valid {schema.__name__} data")
    return result


def extract_case(file_name: str, document_text: str) -> CaseExtraction:
    """Task 1: document -> structured case data."""
    return _run_structured(
        EXTRACTION_PROMPT,
        CaseExtraction,
        {"file_name": file_name, "document_text": document_text},
    )


def generate_email(extraction: CaseExtraction, document_text: str) -> CustomerEmail:
    """Task 2: extracted data -> professional customer email."""
    return _run_structured(
        EMAIL_PROMPT,
        CustomerEmail,
        {"case_json": extraction.model_dump_json(indent=2), "document_text": document_text},
    )


def generate_summary(extraction: CaseExtraction, document_text: str) -> CaseSummary:
    """Task 3: extracted data -> internal management summary."""
    return _run_structured(
        SUMMARY_PROMPT,
        CaseSummary,
        {"case_json": extraction.model_dump_json(indent=2), "document_text": document_text},
    )