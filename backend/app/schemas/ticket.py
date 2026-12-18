from datetime import datetime
import uuid

from pydantic import ConfigDict, field_validator
from sqlmodel import Field, SQLModel

from app.models.models import PriorityEnum, TicketStatusEnum


class TicketBase(SQLModel):
    title: str = Field(min_length=5, max_length=120)
    description: str = Field(min_length=10, max_length=5000)
    priority: PriorityEnum = Field(default=PriorityEnum.MEDIUM)
    status: TicketStatusEnum = Field(default=TicketStatusEnum.OPEN)


class TicketCreate(SQLModel):
    title: str = Field(min_length=5, max_length=120)
    description: str = Field(min_length=10, max_length=5000)
    priority: PriorityEnum = Field(default=PriorityEnum.MEDIUM)

    @field_validator("title", mode="before")
    @classmethod
    def trim_title(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip()
        return value


class TicketUpdate(SQLModel):
    title: str | None = Field(default=None, min_length=5, max_length=120)
    description: str | None = Field(default=None, min_length=10, max_length=5000)
    status: TicketStatusEnum | None = Field(default=None)
    priority: PriorityEnum | None = Field(default=None)


class TicketStatusUpdate(SQLModel):
    status: TicketStatusEnum


class TicketResponse(SQLModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    ticket_code: str
    title: str
    description: str
    status: TicketStatusEnum
    priority: PriorityEnum
    created_by: uuid.UUID
    created_at: datetime
    updated_at: datetime


class TicketListItem(TicketResponse):
    creator_name: str


class TicketListResponse(SQLModel):
    items: list[TicketListItem]
    total: int


