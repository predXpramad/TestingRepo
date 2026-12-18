import uuid

from fastapi import APIRouter, Depends, Query, status

from app.models.models import TicketStatusEnum, Tickets, Users
from app.routers.dependency import get_current_user, get_ticket_service
from app.schemas.ticket import (
    TicketCreate,
    TicketListResponse,
    TicketResponse,
    TicketStatusUpdate,
)
from app.services.ticket_service import TicketService

router = APIRouter(prefix="/api/v1/tickets", tags=["ticket"])


@router.get(
    "",
    response_model=TicketListResponse,
    status_code=status.HTTP_200_OK,
)
def get_tickets(
    ticket_status: TicketStatusEnum | None = Query(default=None, alias="status"),
    search: str | None = Query(default=None),
    current_user: Users = Depends(get_current_user),
    ticket_service: TicketService = Depends(get_ticket_service),
) -> TicketListResponse:
    return ticket_service.list_tickets(
        user_id=current_user.id,
        ticket_status=ticket_status,
        search=search,
    )


@router.post(
    "",
    response_model=TicketResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_ticket(
    payload: TicketCreate,
    current_user: Users = Depends(get_current_user),
    ticket_service: TicketService = Depends(get_ticket_service),
) -> Tickets:
    return ticket_service.create_ticket(user_id=current_user.id, payload=payload)


@router.patch(
    "/{ticket_id}/status",
    response_model=TicketResponse,
    status_code=status.HTTP_200_OK,
)
def update_ticket_status(
    ticket_id: uuid.UUID,
    payload: TicketStatusUpdate,
    current_user: Users = Depends(get_current_user),
    ticket_service: TicketService = Depends(get_ticket_service),
) -> Tickets:
    return ticket_service.update_ticket_status(
        ticket_id=ticket_id,
        user_id=current_user.id,
        new_status=payload.status,
    )

