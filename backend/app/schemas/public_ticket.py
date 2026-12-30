from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime


class PublicMessageResponse(BaseModel):
    sender_type: str
    content: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PublicTicketResponse(BaseModel):
    ticket_number: str
    status: str
    category: str | None = None
    created_at: datetime
    resolved_at: datetime | None = None
    messages: list[PublicMessageResponse]

    model_config = ConfigDict(from_attributes=True)
    
    
class PublicMessageCreate(BaseModel):
    content: str = Field(min_length=1, max_length=5000)