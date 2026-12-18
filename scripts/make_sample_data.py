"""Creates sample complaint documents (txt, pdf, docx) in the data/ folder."""
from pathlib import Path

from docx import Document
from fpdf import FPDF
from fpdf.enums import XPos, YPos

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

COMPLAINTS = {
    "complaint_001.txt": """
CUSTOMER COMPLAINT FORM
Customer Name: Priya Sharma
Email: priya.sharma@example.com
Phone: +91 98200 11111
Service: SwiftNet Fiber Broadband (Plan: 200 Mbps)
Date Received: 02-Nov-2026

Complaint Details:
My internet connection has been completely down for 5 days. I work from home
and this has caused me serious trouble. I called support three times.

Resolution Provided:
Technician visited on 07-Nov-2026 and replaced the faulty router. Connection
restored. A service credit of Rs. 500 was applied to the next bill.

Escalation: Not required.
Supporting Documents: Screenshot of speed test attached.
Case Status: Resolved
""",
    "complaint_002.pdf": """
COMPLAINT REGISTER - HomeKart Online Store
Customer: Rahul Mehta
Email: rahul.m@example.com
Mobile: +91 99876 54321
Product: Double-door refrigerator, Order #HK-778812

Issue:
The refrigerator was delivered on 10-Nov-2026 with a large dent on the left
door. I requested a replacement the same day. The agent said they would check
and call back. It has been 10 days and nobody has contacted me. If this is not
solved I will approach the consumer forum.

Resolution: None provided yet.
Escalation: Escalated to Customer Care Supervisor on 20-Nov-2026.
Attachments: 4 photos of the damaged door.
Status: Open - Escalated
""",
    "complaint_003.docx": """
PayEase Bank - Card Dispute Note
Name of Customer: Anita Desai
Email ID: anita.desai@example.com

Description:
I was charged twice for the same purchase of Rs. 2,499 at an electronics
store on 15-Nov-2026 on my PayEase credit card ending 4421.

Action Taken:
The duplicate transaction was verified by the dispute team. A refund of
Rs. 2,499 has been initiated and should reflect in 5-7 business days.

Escalation: No.
Supporting document: Copy of card statement provided by customer.
Current Status: In Progress
""",
    "complaint_004.txt": """
Feedback received via email
From: Vikram Singh <vikram.singh@example.com>
Phone: +91 90000 22222
Service: QuickCab ride on 18-Nov-2026

Message:
I left my laptop bag in the cab and the driver, Mr. Ramesh, returned it to my
home within an hour. I just want to thank your team for such honest service.
No action needed from your side.

Status: Closed
""",
    "complaint_005.pdf": """
GRIEVANCE - CareShield Health Insurance
Policy Holder: Sneha Iyer
Email: sneha.iyer@example.com
Phone: +91 98111 33333
Claim ID: CS-2026-55190

Complaint:
My hospitalisation claim was rejected stating that the discharge summary was
missing. I had uploaded the discharge summary on the portal on 05-Nov-2026.
I request that my claim be reviewed again.

Resolution: Claim rejection under review. No final decision yet.
Escalation: Customer requested escalation to the Grievance Redressal Officer.
Supporting Documents: Not mentioned.
Status: Escalated
""",
    "complaint_006.docx": """
FoodNow App - Customer Chat Transcript Summary
Customer Name: Arjun Nair
Phone: +91 97000 44444
Order ID: FN-90213, placed on 21-Nov-2026

Issue:
Two items (paneer tikka and garlic naan) were missing from my order. I raised
it in the app chat but the chat was closed by the agent without any refund.

Resolution: No refund issued so far.
Escalation: Not yet.
Supporting Documents: Photo of delivered items shared in chat.
Status: Open
""",
}


def write_txt(path: Path, text: str) -> None:
    path.write_text(text.strip(), encoding="utf-8")


def write_docx(path: Path, text: str) -> None:
    document = Document()
    for line in text.strip().splitlines():
        document.add_paragraph(line)
    document.save(path)


def write_pdf(path: Path, text: str) -> None:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=11)
    for line in text.strip().splitlines():
        pdf.multi_cell(0, 6, line or " ", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.output(str(path))


WRITERS = {".txt": write_txt, ".docx": write_docx, ".pdf": write_pdf}


def main() -> None:
    DATA_DIR.mkdir(exist_ok=True)
    for file_name, text in COMPLAINTS.items():
        path = DATA_DIR / file_name
        WRITERS[path.suffix](path, text)
        print(f"Created {path.name}")

    # Two bad files to demonstrate error handling
    (DATA_DIR / "corrupted_007.pdf").write_bytes(b"this is not a real pdf")
    (DATA_DIR / "notes.csv").write_text("unsupported,file", encoding="utf-8")
    print("Created corrupted_007.pdf and notes.csv (for error-handling demo)")


if __name__ == "__main__":
    main()