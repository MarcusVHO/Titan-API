from .repository import UserRepository
from .service import UserService
from sqlalchemy.orm import Session
from fastapi import Depends
from app.database import get_db_session


def get_users_service(db:Session = Depends(get_db_session)):
    repository = UserRepository(db)
    service = UserService(repository)
    return service