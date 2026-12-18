"""Orchestrates the per-document workflow and the batch run."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from src.config import settings
from src.loaders import DocumentLoadError, find_documents, load_document
from src.logger import get_logger
from src.schemas import CaseResult
from src.tasks import extract_case, generate_email, generate_summary

logger = get_logger(__name__)


def process_document(path: Path) -> CaseResult:
    """Run load -> extract -> (email + summary in parallel) for one file."""
    logger.info("Processing %s", path.name)
    try:
        text = load_document(path)

        # Step 1 (sequential): everything else depends on this
        extraction = extract_case(path.name, text)
        logger.info("Extracted %s: category=%s, status=%s", path.name,
                    extraction.complaint_category, extraction.overall_case_status)

        # Steps 2 and 3 (parallel): independent of each other
        with ThreadPoolExecutor(max_workers=2) as pool:
            email_future = pool.submit(generate_email, extraction, text)
            summary_future = pool.submit(generate_summary, extraction, text)
            response_email = email_future.result()
            case_summary = summary_future.result()

        logger.info("Finished %s", path.name)
        return CaseResult(file_name=path.name, status="Success", extraction=extraction,
                          response_email=response_email, case_summary=case_summary)

    except DocumentLoadError as exc:
        logger.error("File error for %s: %s", path.name, exc)
        return CaseResult(file_name=path.name, status="Failed", error=str(exc))
    except Exception as exc:  # LLM, network or validation failure
        logger.exception("AI processing failed for %s", path.name)
        return CaseResult(file_name=path.name, status="Failed", error=f"AI processing error: {exc}")


def run_batch(data_dir: Path) -> list[CaseResult]:
    """Process every supported document in data_dir."""
    files = find_documents(data_dir)
    if not files:
        logger.warning("No supported documents found in %s", data_dir)
        return []

    logger.info("Found %d documents. Processing with %d workers.", len(files), settings.max_workers)
    with ThreadPoolExecutor(max_workers=settings.max_workers) as pool:
        return list(pool.map(process_document, files))