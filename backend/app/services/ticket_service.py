from datetime import UTC, datetime
import uuid

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError

from app.models.models import TicketStatusEnum, Tickets
from app.repositories.ticket_repository import TicketRepository
from app.repositories.user_repository import UserRepository
from app.schemas.ticket import TicketCreate

MAX_TICKET_CODE_ATTEMPTS = 5


def _is_ticket_code_conflict(exc: IntegrityError) -> bool:
    """Return True when IntegrityError was caused by a duplicate ticket_code."""
    return "ticket_code" in str(exc.orig).lower()


class TicketService:
    def __init__(
        self,
        ticket_repo: TicketRepository,
        user_repo: UserRepository,
    ) -> None:
        self.user_repo = user_repo
        self.ticket_repo = ticket_repo

    def generate_ticket_code(self, year: int | None = None) -> str:
        """Generate the next sequential ticket_code in TKT-YYYY-NNNN format."""
        target_year = year or datetime.now(UTC).year
        prefix = f"TKT-{target_year}-"
        latest_code = self.ticket_repo.get_latest_ticket_code_by_prefix(prefix)

        if latest_code is None:
            next_seq = 1
        else:
            seq_part = latest_code.removeprefix(prefix)
            next_seq = int(seq_part) + 1 if seq_part.isdigit() else 1

        return f"{prefix}{next_seq:04d}"

    def create_ticket(
        self,
        user_id: uuid.UUID,
        payload: TicketCreate,
        ticket_status: TicketStatusEnum = TicketStatusEnum.OPEN,
    ) -> Tickets:
        """Automatically assign a unique ticket_code and persist the new ticket."""
        for attempt in range(MAX_TICKET_CODE_ATTEMPTS):
            ticket_code = self.generate_ticket_code()
            try:
                return self.ticket_repo.create(
                    ticket_code=ticket_code,
                    title=payload.title,
                    description=payload.description,
                    status=ticket_status,
                    priority=payload.priority,
                    created_by=user_id,
                )
            except IntegrityError as exc:
                if attempt == MAX_TICKET_CODE_ATTEMPTS - 1 or not _is_ticket_code_conflict(exc):
                    if _is_ticket_code_conflict(exc):
                        raise HTTPException(
                            status_code=status.HTTP_409_CONFLICT,
                            detail="Could not generate a unique ticket code. Please retry.",
                        ) from exc
                    raise

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Could not generate a unique ticket code. Please retry.",
        )








