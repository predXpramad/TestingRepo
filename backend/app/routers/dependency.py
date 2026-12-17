import uuid

import jwt
from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import decode_access_token
from app.db.session import get_session
from app.models.models import Users
from app.repositories.ticket_repository import TicketRepository
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService
from app.services.ticket_service import TicketService


def get_user_repository(db: Session = Depends(get_session)) -> UserRepository:
    return UserRepository(db)


def get_ticket_repository(db: Session = Depends(get_session)) -> TicketRepository:
    return TicketRepository(db)


def get_auth_service(
    user_repository: UserRepository = Depends(get_user_repository),
) -> AuthService:
    return AuthService(user_repository)


def get_ticket_service(
    ticket_repository: TicketRepository = Depends(get_ticket_repository),
    user_repository: UserRepository = Depends(get_user_repository),
) -> TicketService:
    return TicketService(ticket_repository, user_repository)


def _extract_token(request: Request) -> str | None:
    """Extract JWT from Authorization Bearer header or auth cookie."""
    auth_header = request.headers.get("Authorization")
    if auth_header:
        scheme, _, credentials = auth_header.partition(" ")
        if scheme.lower() == "bearer" and credentials.strip():
            return credentials.strip()
    return request.cookies.get(settings.cookie_name)


def get_current_user(
    request: Request,
    user_repository: UserRepository = Depends(get_user_repository),
) -> Users:
    token = _extract_token(request)
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )

    try:
        subject = decode_access_token(token)
        user_id = uuid.UUID(str(subject))
    except (jwt.InvalidTokenError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        ) from None

    user = user_repository.get_by_id(user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )

    return user
