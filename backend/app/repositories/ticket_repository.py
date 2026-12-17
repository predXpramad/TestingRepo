from datetime import UTC, datetime
import uuid

from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.models.models import PriorityEnum, TicketStatusEnum, Tickets


class TicketRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_latest_ticket_code_by_prefix(self, prefix: str) -> str | None:
        """Return the highest ticket_code matching the given prefix (e.g. 'TKT-2026-')."""
        stmt = (
            select(Tickets.ticket_code)
            .where(Tickets.ticket_code.like(f"{prefix}%"))
            .order_by(func.length(Tickets.ticket_code).desc(), Tickets.ticket_code.desc())
            .limit(1)
        )
        return self.db.scalar(stmt)

    def count_by_user(self, user_id: uuid.UUID) -> int:
        """Return the number of tickets created by the given user."""
        stmt = select(func.count()).select_from(Tickets).where(Tickets.created_by == user_id)
        return int(self.db.scalar(stmt) or 0)

    def create(
        self,
        ticket_code: str,
        title: str,
        description: str,
        priority: PriorityEnum,
        created_by: uuid.UUID,
        status: TicketStatusEnum = TicketStatusEnum.OPEN,
        id: uuid.UUID | None = None,
        created_at: datetime | None = None,
        updated_at: datetime | None = None,
    ) -> Tickets:
        """Persist a new ticket record with the generated ticket_code."""
        now = datetime.now(UTC)
        ticket = Tickets(
            id=id or uuid.uuid4(),
            ticket_code=ticket_code,
            title=title,
            description=description,
            status=status,
            priority=priority,
            created_by=created_by,
            created_at=created_at or now,
            updated_at=updated_at or now,
        )

        self.db.add(ticket)
        try:
            self.db.commit()
        except SQLAlchemyError:
            self.db.rollback()
            raise
        self.db.refresh(ticket)
        return ticket


