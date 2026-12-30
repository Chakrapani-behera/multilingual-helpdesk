from pydantic import BaseModel, EmailStr, Field, ConfigDict,model_validator
from typing import Literal
from datetime import datetime
class TicketCreate(BaseModel):
    customer_name: str = Field(min_length=2, max_length=100)
    customer_email: EmailStr
    message: str = Field(min_length=5, max_length=5000)

class EmailTicketImport(BaseModel):
    customer_name: str = Field(min_length=2, max_length=100)
    customer_email: EmailStr
    subject: str = Field(min_length=3, max_length=200)
    body: str = Field(min_length=5, max_length=5000)
    
class TicketResponse(BaseModel):
    id: int
    ticket_number: str
    customer_name: str
    customer_email: str
    status: str
    queue_id: int

    model_config = ConfigDict(from_attributes=True)


class TicketReview(BaseModel):
    action: Literal["confirm", "correct"]

    corrected_language: Literal["english", "hindi", "bangla"] | None = None

    corrected_script: Literal["latin", "devanagari", "bengali"] | None = None

    corrected_category: Literal[
        "security", "billing", "account", "technical", "other"
    ] | None = None

    corrected_urgency: Literal["low", "medium", "high"] | None = None

    corrected_queue_id: int | None = Field(default=None, gt=0)

    @model_validator(mode="after")
    def validate_review(self):
        if self.action == "confirm":
            if any([
                self.corrected_language is not None,
                self.corrected_script is not None,
                self.corrected_category is not None,
                self.corrected_urgency is not None,
                self.corrected_queue_id is not None
            ]):
                raise ValueError(
                    "Confirmation cannot contain correction fields"
                )

        if self.action == "correct":
            if all([
                self.corrected_language is None,
                self.corrected_script is None,
                self.corrected_category is None,
                self.corrected_urgency is None,
                self.corrected_queue_id is None
            ]):
                raise ValueError(
                    "Provide at least one correction"
                )

        return self
    
    



class QueueSummary(BaseModel):
    id: int
    name: str

    model_config = ConfigDict(from_attributes=True)


class MessageResponse(BaseModel):
    id: int
    sender_type: str
    sender_id: int | None
    content: str
    is_internal: bool
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class TicketListResponse(BaseModel):
    id: int
    ticket_number: str
    customer_name: str
    customer_email: str
    language: str | None
    script: str | None
    category: str | None
    urgency: str | None
    confidence: float | None
    status: str
    queue: QueueSummary | None
    created_at: datetime
    classification_status: str
    model_config = ConfigDict(from_attributes=True)


class TicketDetailResponse(TicketListResponse):
    messages: list[MessageResponse]
    first_response_due_at: datetime | None = None
    resolution_due_at: datetime | None = None
    resolved_at: datetime | None = None
    first_response_sla_status: str
    resolution_sla_status: str
    first_response_remaining_seconds: int | None = None
    resolution_remaining_seconds: int | None = None
    
    
class MessageCreate(BaseModel):
    content: str = Field(min_length=1, max_length=5000)
    is_internal: bool = False
    
    
class TicketStatusUpdate(BaseModel):
    status: Literal[
        "open",
        "in_progress",
        "resolved",
        "closed"
    ]


from pydantic import BaseModel
from typing import Literal


class ManualClassification(BaseModel):
    language: Literal["english", "hindi", "bangla"]

    script: Literal["latin", "devanagari", "bengali"]

    category: Literal[
        "security",
        "billing",
        "account",
        "technical",
        "other"
    ]

    urgency: Literal["low", "medium", "high"]
    queue_id: int | None = None