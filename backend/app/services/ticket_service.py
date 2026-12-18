from datetime import UTC, datetime
import uuid

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError

from app.models.models import TicketStatusEnum, Tickets
from app.repositories.ticket_repository import TicketRepository
from app.repositories.user_repository import UserRepository
from app.schemas.ticket import TicketCreate, TicketListItem, TicketListResponse

MAX_TICKET_CODE_ATTEMPTS = 5


def _is_ticket_code_conflict(exc: IntegrityError) -> bool:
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
        target_year = year or datetime.now(UTC).year
        prefix = f"TKT-{target_year}-"
        latest_code = self.ticket_repo.get_latest_ticket_code_by_prefix(prefix)

        if latest_code is None:
            next_seq = 1
        else:
            seq_part = latest_code.removeprefix(prefix)
            next_seq = int(seq_part) + 1 if seq_part.isdigit() else 1

        return f"{prefix}{next_seq:04d}"

    def list_tickets(
        self,
        user_id: uuid.UUID,
        ticket_status: TicketStatusEnum | None = None,
        search: str | None = None,
    ) -> TicketListResponse:
        rows = self.ticket_repo.get_user_tickets(
            user_id=user_id,
            status=ticket_status,
            search=search,
        )
        items = [
            TicketListItem(
                id=ticket.id,
                ticket_code=ticket.ticket_code,
                title=ticket.title,
                description=ticket.description,
                status=ticket.status,
                priority=ticket.priority,
                created_by=ticket.created_by,
                creator_name=creator_name,
                created_at=ticket.created_at,
                updated_at=ticket.updated_at,
            )
            for ticket, creator_name in rows
        ]
        return TicketListResponse(items=items, total=len(items))

    def create_ticket(
        self,
        user_id: uuid.UUID,
        payload: TicketCreate,
        ticket_status: TicketStatusEnum = TicketStatusEnum.OPEN,
    ) -> Tickets:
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

    def update_ticket_status(
        self,
        ticket_id: uuid.UUID,
        user_id: uuid.UUID,
        new_status: TicketStatusEnum,
    ) -> Tickets:
        ticket = self.ticket_repo.get_by_id(ticket_id)
        if ticket is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Ticket not found",
            )

        if ticket.created_by != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="ERR_TICKET_OWNERSHIP_VIOLATION: Not authorized to modify this ticket",
            )

        if ticket.status == TicketStatusEnum.RESOLVED and new_status == TicketStatusEnum.OPEN:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="ERR_INVALID_STATUS_TRANSITION: Resolved tickets cannot be reopened directly; move to IN_PROGRESS first",
            )

        return self.ticket_repo.update_status(ticket=ticket, status=new_status)









