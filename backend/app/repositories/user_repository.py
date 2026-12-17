from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, joinedload
from datetime import datetime
import uuid
from app.models.models import Users

from app.models.models import Users

class UserRepository:
    def __init__(self, db:Session) -> None:
        self.db = db

    def get_by_email(self, email: str) -> Users | None:
        normalized_email = email.strip().lower()
        stmt = select(Users).where(Users.email == normalized_email)
        return self.db.scalar(stmt)

    def get_by_id(self, user_id: uuid.UUID | str) -> Users | None:
        stmt = select(Users).where(Users.id == user_id)
        return self.db.scalar(stmt)

    def get_by_full_name(self, full_name: str) -> Users | None:
        normalized_full_name = full_name.strip().lower()
        stmt = select(Users).where(Users.full_name == normalized_full_name)
        return self.db.scalar(stmt)


    def create(self,
               full_name: str,
               email: str,
               hashed_password: str,
               ) -> Users:
        user = Users(
            full_name = full_name,
            email = email,
            hashed_password=hashed_password, 
        )

        self.db.add(user)

        try:
            self.db.commit()
        except SQLAlchemyError:
            self.db.rollback()
            raise
        finally:
            self.db.refresh(user)

        return user