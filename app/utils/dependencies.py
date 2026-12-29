# from fastapi import Depends, HTTPException, status
# from fastapi.security import OAuth2PasswordBearer
# from sqlalchemy.orm import Session
# from sqlalchemy import select

# from app.core.database import get_db
# from models import User
# from security import decode_access_token

# oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


# def get_current_user(
#     token: str = Depends(oauth2_scheme),
#     db: Session = Depends(get_db),
# ) -> User:
#     credentials_exception = HTTPException(
#         status_code=status.HTTP_401_UNAUTHORIZED,
#         detail="Could not validate credentials",
#         headers={"WWW-Authenticate": "Bearer"},
#     )
#     user_id = decode_access_token(token)
#     if user_id is None:
#         raise credentials_exception
#     user = db.execute(select(User).where(User.id == user_id)).scalar_one_or_none()
#     if user is None or not user.isActive:
#         raise credentials_exception
#     return user


# def get_current_active_user(user: User = Depends(get_current_user)) -> User:
#     if not user.isActive:
#         raise HTTPException(status_code=400, detail="Inactive user")
#     return user



# app/api/deps.py
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.user_service import UserService
from app.models.sql_models import User
from app.utils.security import decode_access_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    cred_exc = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    user_id = decode_access_token(token)
    if user_id is None:
        raise cred_exc
    service = UserService()
    user = service.get_by_id(user_id, db)
    if not user:
        raise cred_exc
    return user


def get_current_active_user(user=Depends(get_current_user)):
    if not getattr(user, "isActive", True):
        raise HTTPException(status_code=400, detail="Inactive user")
    return user