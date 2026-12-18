"""Saves per-case output files and the consolidated CSV report."""
import csv
from pathlib import Path

from src.logger import get_logger
from src.schemas import CaseResult

logger = get_logger(__name__)

CSV_COLUMNS = [
    "file_name", "processing_status", "error",
    "customer_name", "email", "phone_number", "product_or_service",
    "complaint_category", "is_complaint", "escalation_required",
    "supporting_document_available", "overall_case_status",
    "issue_description", "resolution_provided",
    "recommended_next_action", "email_subject",
]


def _email_text(result: CaseResult) -> str:
    return (f"To: {result.extraction.email}\n"
            f"Subject: {result.response_email.subject}\n\n"
            f"{result.response_email.body}\n")


def _summary_markdown(result: CaseResult) -> str:
    s = result.case_summary
    return (f"# Case Summary: {result.file_name}\n\n"
            f"**Customer:** {result.extraction.customer_name}  \n"
            f"**Category:** {result.extraction.complaint_category}  \n"
            f"**Escalation required:** {result.extraction.escalation_required}\n\n"
            f"## Case overview\n{s.case_overview}\n\n"
            f"## Key issue\n{s.key_issue}\n\n"
            f"## Action taken\n{s.action_taken}\n\n"
            f"## Current status\n{s.current_status}\n\n"
            f"## Recommended next action\n{s.recommended_next_action}\n")


def _csv_row(result: CaseResult) -> dict:
    row = {"file_name": result.file_name, "processing_status": result.status,
           "error": result.error or ""}
    if result.extraction:
        row.update(result.extraction.model_dump())
    if result.case_summary:
        row["recommended_next_action"] = result.case_summary.recommended_next_action
    if result.response_email:
        row["email_subject"] = result.response_email.subject
    return row


def save_outputs(results: list[CaseResult], output_dir: Path) -> None:
    folders = {name: output_dir / name
               for name in ("structured_data", "customer_emails", "case_summaries")}
    for folder in folders.values():
        folder.mkdir(parents=True, exist_ok=True)

    for result in results:
        if result.status != "Success":
            continue
        stem = Path(result.file_name).stem
        (folders["structured_data"] / f"{stem}.json").write_text(
            result.extraction.model_dump_json(indent=2), encoding="utf-8")
        (folders["customer_emails"] / f"{stem}_email.txt").write_text(
            _email_text(result), encoding="utf-8")
        (folders["case_summaries"] / f"{stem}_summary.md").write_text(
            _summary_markdown(result), encoding="utf-8")

    report_path = output_dir / "final_report.csv"
    with report_path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_COLUMNS, extrasaction="ignore", restval="")
        writer.writeheader()
        for result in results:
            writer.writerow(_csv_row(result))
    logger.info("Saved report to %s", report_path)