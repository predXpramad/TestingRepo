from datetime import UTC, datetime, timezone
from sqlalchemy import Column, String, ForeignKey,Text
from sqlalchemy import Enum as SAEnum
from sqlalchemy import Index

from sqlmodel import Field, SQLModel
from enum import Enum
import uuid


class TicketStatusEnum(str, Enum):
      OPEN = "OPEN"
      IN_PROGRESS = "IN_PROGRESS"
      RESOLVED = "RESOLVED"

class PriorityEnum(str, Enum):
      LOW = "LOW"
      MEDIUM = "MEDIUM"
      HIGH = "HIGH"


class Users(SQLModel, table=True):
        __tablename__ = "users"

        id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
        full_name : str = Field(max_length=100, nullable=False)
        email: str = Field(nullable=False, unique=True)
        hashed_password: str = Field(nullable=False)
        created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))



class Tickets(SQLModel, table=True):
    __tablename__ = "tickets"

    __table_args__ = (
        Index("idx_tickets_user_status", "created_by", "status"),
    )

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    ticket_code: str = Field(
        unique=True,
        nullable=False,
        max_length=20,
        schema_extra={"pattern": r"^TKT-\d{4}-\d{4}$"}
    )

    title: str = Field(nullable=False, max_length=120)

    description : str = Field(sa_column=Column(Text, nullable=False))

    status : TicketStatusEnum = Field(
        default=TicketStatusEnum.OPEN,
        sa_column= Column(
              SAEnum(TicketStatusEnum, native_enum=False),
              nullable=False,
              server_default="OPEN"
        )
        )

    priority : PriorityEnum = Field(
        default=PriorityEnum.MEDIUM,
        sa_column= Column(
              SAEnum(PriorityEnum, native_enum=False),
              nullable=False,
              server_default="MEDIUM"
        )
        )
    created_by : uuid.UUID = Field(
        sa_column=Column(
              ForeignKey('users.id', ondelete='CASCADE'),
              nullable=False
        )
        
    )
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at : datetime = Field(
          default_factory=lambda: datetime.now(UTC),
          sa_column_kwargs={"onupdate": lambda: datetime.now(timezone.utc)}
    )

"""
Column	Type	Constraints
id	UUID or SERIAL	PRIMARY KEY
ticket_code	VARCHAR(20)	UNIQUE NOT NULL (Format: TKT-YYYY-<4-digit-seq>, e.g., TKT-2026-0001)
title	VARCHAR(120)	NOT NULL
description	TEXT	NOT NULL
status	VARCHAR(20)	NOT NULL DEFAULT 'OPEN' (OPEN, IN_PROGRESS, RESOLVED)
priority	VARCHAR(10)	NOT NULL DEFAULT 'MEDIUM' (LOW, MEDIUM, HIGH)
created_by	UUID or INT	NOT NULL REFERENCES users(id) ON DELETE CASCADE
created_at	TIMESTAMPTZ	NOT NULL DEFAULT NOW()
updated_at	TIMESTAMPTZ	NOT NULL DEFAULT NOW()
"""