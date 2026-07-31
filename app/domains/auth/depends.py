from sqlalchemy.orm import Session
from fastapi import Depends
from .repository import AuthRepository
from .service import AuthService
from app.database.depends import get_db_session
from app.domains.users.repository import UserRepository




def get_auth_service(db:Session = Depends(get_db_session))->AuthService:
    repository = AuthRepository(db)
    user_repository = UserRepository(db)
    service = AuthService(repository, user_repository)
    return service


    