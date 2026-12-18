"""Pydantic schemas that define the exact shape of every LLM output."""
from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator

NOT_PROVIDED = "Not provided"
YesNo = Literal["Yes", "No"]

ComplaintCategory = Literal[
    "Billing/Payment",
    "Product Defect/Damage",
    "Service Outage",
    "Delivery/Order Issue",
    "Insurance/Claims",
    "Customer Service",
    "Feedback/Compliment",
    "Other",
]

CaseStatus = Literal["Open", "In Progress", "Escalated", "Resolved", "Closed"]


class CaseExtraction(BaseModel):
    """Structured facts extracted from one complaint document."""

    customer_name: str = Field(description="Customer's full name, or 'Not provided'.")
    email: str = Field(description="Customer email exactly as written, or 'Not provided'.")
    phone_number: str = Field(description="Customer phone exactly as written, or 'Not provided'.")
    product_or_service: str = Field(description="Product or service involved, or 'Not provided'.")
    complaint_category: ComplaintCategory = Field(description="Closest matching category.")
    issue_description: str = Field(description="1-3 sentence neutral summary of the issue.")
    resolution_provided: str = Field(
        description="What the company has done so far, or 'None provided'."
    )
    is_complaint: YesNo = Field(
        description="'Yes' if the customer reports a problem; 'No' for praise or feedback only."
    )
    escalation_required: YesNo = Field(
        description="'Yes' if the document says it was escalated or escalation was requested."
    )
    supporting_document_available: YesNo = Field(
        description="'Yes' only if attachments, photos, screenshots or statements are mentioned."
    )
    overall_case_status: CaseStatus = Field(description="Current status of the case.")

    @field_validator("customer_name", "email", "phone_number", "product_or_service", mode="before")
    @classmethod
    def fill_blank_values(cls, value):
        """Turn empty or missing values into 'Not provided'."""
        if value is None or str(value).strip() == "":
            return NOT_PROVIDED
        return str(value).strip()


class CustomerEmail(BaseModel):
    subject: str = Field(description="Short, specific email subject line.")
    body: str = Field(description="Full email body including greeting and sign-off.")


class CaseSummary(BaseModel):
    case_overview: str = Field(description="Who, what, when in 1-2 sentences.")
    key_issue: str = Field(description="The core problem in one sentence.")
    action_taken: str = Field(description="What the company has done so far.")
    current_status: str = Field(description="Current state of the case.")
    recommended_next_action: str = Field(description="One practical next step for the team.")


class CaseResult(BaseModel):
    """Everything produced for one input file, success or failure."""

    file_name: str
    status: Literal["Success", "Failed"]
    error: Optional[str] = None
    extraction: Optional[CaseExtraction] = None
    response_email: Optional[CustomerEmail] = None
    case_summary: Optional[CaseSummary] = None