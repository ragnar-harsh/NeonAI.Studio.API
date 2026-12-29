from sqlalchemy.orm import Session
from typing import List, Optional
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException, status
from ..models.sql_models import User
from ..models.pydantic_models import UserCreate, UserUpdate
from sqlalchemy import select, or_
from app.utils.security import hash_password
from app.models.pydantic_models import RegisterRequest
from .base_service import BaseService

class UserService(BaseService[User, UserCreate, UserUpdate]):
    # def __init__(self, db: Session):
    def __init__(self):
        super().__init__(User)
        # self.db = db
    
    def get_by_username(self, db: Session, username: str) -> Optional[User]:
        return db.query(User).filter(User.username == username).first()
    
    def get_by_email(self, db: Session, email: str) -> Optional[User]:
        return db.query(User).filter(User.email == email).first()
    
    def get_active_users(self, db: Session) -> List[User]:
        return db.query(User).filter(User.isActive == True).all()
    
    def create(self, db: Session, obj_in: UserCreate) -> User:
        # Check for duplicates
        if self.get_by_username(db, obj_in.username):
            raise HTTPException(status_code=400, detail="Username already exists")
        if self.get_by_email(db, obj_in.email):
            raise HTTPException(status_code=400, detail="Email already exists")
        return super().create(db, obj_in)


#     from fastapi import HTTPException, status
# from sqlalchemy.orm import Session

# from models import User


# class UserService:

    def get_by_id(self, user_id: int, db: Session) -> User | None:
        return db.execute(
            select(User).where(User.id == user_id)
        ).scalar_one_or_none()

    def get_by_email(self, email: str, db: Session) -> User | None:
        return db.execute(
            select(User).where(User.email == email)
        ).scalar_one_or_none()

    def get_by_username(self, username: str, db: Session) -> User | None:
        return db.execute(
            select(User).where(User.username == username)
        ).scalar_one_or_none()

    def get_by_email_or_username(self, identifier: str, db: Session) -> User | None:
        return db.execute(
            select(User).where(
                or_(User.email == identifier, User.username == identifier)
            )
        ).scalar_one_or_none()

    def create_user(self, payload: RegisterRequest, db: Session) -> User:
        # Check uniqueness with a single query
        existing = db.execute(
            select(User).where(
                or_(User.email == payload.email, User.username == payload.username)
            )
        ).scalar_one_or_none()

        if existing:
            if existing.email == payload.email:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email already registered",
                )
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already taken",
            )

        user = User(
            name=payload.name,
            username=payload.username,
            email=payload.email,
            role=payload.role,
            hashed_password=hash_password(payload.password),
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user