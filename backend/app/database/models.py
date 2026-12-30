from sqlalchemy import (
    String,
    Integer,
    Text,
    Boolean,
    Float,
    DateTime,
    ForeignKey,
    func
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

from datetime import datetime

from .connection import Base
from sqlalchemy import JSON

# 1. Users table
class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str] = mapped_column(String(100))

    email: Mapped[str] = mapped_column(
        String(150),
        unique=True,
        index=True
    )

    password_hash: Mapped[str] = mapped_column(String(255))

    role: Mapped[str] = mapped_column(String(20), default="agent")

    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    assigned_tickets: Mapped[list["Ticket"]] = relationship(
        back_populates="assigned_agent"
    )

# 8. Refresh token sessions
class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    id: Mapped[int] = mapped_column(primary_key=True)

    token_id: Mapped[str] = mapped_column(
        String(36),
        unique=True,
        index=True
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        index=True
    )

    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True)
    )

    is_revoked: Mapped[bool] = mapped_column(
        Boolean,
        default=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )


# 2. Queues table
class Queue(Base):
    __tablename__ = "queues"

    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str] = mapped_column(
        String(50),
        unique=True
    )

    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    tickets: Mapped[list["Ticket"]] = relationship(
        back_populates="queue",
        foreign_keys="Ticket.queue_id"
    )
    # Add inside Queue class
    routing_rules: Mapped[list["RoutingRule"]] = relationship(
        back_populates="queue"
    )


# 3. Tickets table
class Ticket(Base):
    __tablename__ = "tickets"

    id: Mapped[int] = mapped_column(primary_key=True)

    ticket_number: Mapped[str] = mapped_column(
        String(30),
        unique=True,
        index=True
    )

    customer_name: Mapped[str] = mapped_column(String(100))

    customer_email: Mapped[str] = mapped_column(String(150))

    language: Mapped[str | None] = mapped_column(String(20))

    script: Mapped[str | None] = mapped_column(String(20))

    category: Mapped[str | None] = mapped_column(String(30))

    urgency: Mapped[str | None] = mapped_column(String(20))

    confidence: Mapped[float | None] = mapped_column(Float)

    status: Mapped[str] = mapped_column(
        String(20),
        default="open"
    )

    queue_id: Mapped[int | None] = mapped_column(
        ForeignKey("queues.id")
    )

    assigned_agent_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id")
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    first_response_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    messages: Mapped[list["Message"]] = relationship(
        back_populates="ticket",
        cascade="all, delete-orphan"
    )

    queue: Mapped["Queue | None"] = relationship(
        back_populates="tickets",
        foreign_keys=[queue_id]
    )

    assigned_agent: Mapped["User | None"] = relationship(
        back_populates="assigned_tickets"
    )

    events: Mapped[list["TicketEvent"]] = relationship(
        back_populates="ticket",
        cascade="all, delete-orphan"
    )
    classification_status:Mapped[str] = mapped_column(
        String(20),
        default="pending",
        nullable=False
    )

    classification_error:Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    classification_attempts:Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False
    )
    is_synthetic: Mapped[bool] = mapped_column(
        default=False,
        nullable=False
    )
    predicted_language: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True
    )

    predicted_script: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True
    )

    predicted_category: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True
    )

    predicted_urgency: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True
    )

    predicted_confidence: Mapped[float | None] = mapped_column(
        Float,
        nullable=True
    )
    predicted_queue_id: Mapped[int | None] = mapped_column(
        ForeignKey("queues.id"),
        nullable=True
    )
    first_response_due_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )
    resolution_due_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )
    resolved_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

# 4. Messages table
class Message(Base):
    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(primary_key=True)

    ticket_id: Mapped[int] = mapped_column(
        ForeignKey("tickets.id")
    )

    sender_type: Mapped[str] = mapped_column(String(20))

    sender_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"),
        nullable=True
    )

    content: Mapped[str] = mapped_column(Text)

    is_internal: Mapped[bool] = mapped_column(
        Boolean,
        default=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    ticket: Mapped["Ticket"] = relationship(
        back_populates="messages"
    )
    



# 5. Routing rules table
class RoutingRule(Base):
    __tablename__ = "routing_rules"

    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    rule_order: Mapped[int] = mapped_column(
        Integer,
        unique=True,
        nullable=False
    )

    condition_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    conditions: Mapped[dict] = mapped_column(
        JSON,
        nullable=False
    )

    queue_id: Mapped[int] = mapped_column(
        ForeignKey("queues.id"),
        nullable=False
    )

    set_urgency: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    queue: Mapped["Queue"] = relationship(
        back_populates="routing_rules"
    )

# 6. Ticket events table
class TicketEvent(Base):
    __tablename__ = "ticket_events"

    id: Mapped[int] = mapped_column(primary_key=True)

    ticket_id: Mapped[int] = mapped_column(
        ForeignKey("tickets.id")
    )

    actor_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"),
        nullable=True
    )

    event_type: Mapped[str] = mapped_column(String(50))

    details: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    ticket: Mapped["Ticket"] = relationship(
        back_populates="events"
    )


# 7. Classification feedback table
class ClassificationFeedback(Base):
    __tablename__ = "classification_feedback"

    id: Mapped[int] = mapped_column(primary_key=True)

    ticket_id: Mapped[int] = mapped_column(
        ForeignKey("tickets.id")
    )

    predicted_language: Mapped[str | None] = mapped_column(String(20))

    corrected_language: Mapped[str | None] = mapped_column(String(20))

    predicted_category: Mapped[str | None] = mapped_column(String(30))

    corrected_category: Mapped[str | None] = mapped_column(String(30))

    predicted_urgency: Mapped[str | None] = mapped_column(String(20))

    corrected_urgency: Mapped[str | None] = mapped_column(String(20))
    
    predicted_queue_id: Mapped[int | None] = mapped_column(
        ForeignKey("queues.id"),
        nullable=True
    )
    corrected_queue_id: Mapped[int | None] = mapped_column(
        ForeignKey("queues.id"),
        nullable=True
    )
    predicted_script: Mapped[str | None] = mapped_column(String(20))
    corrected_script: Mapped[str | None] = mapped_column(String(20))
    corrected_by: Mapped[int] = mapped_column(
        ForeignKey("users.id")
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )
    review_status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="corrected"
    )

class ModelEndpointSetting(Base):
    __tablename__ = "model_endpoint_settings"

    id: Mapped[int] = mapped_column(primary_key=True)

    provider: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="groq"
    )

    model_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    base_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    encrypted_api_key: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    updated_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"),
        nullable=True
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )