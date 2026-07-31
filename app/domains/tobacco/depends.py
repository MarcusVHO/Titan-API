from fastapi import Depends
from sqlalchemy.orm import Session

from app.database import get_db_session
from .repository import TobaccoRepository
from .service.service import TobaccoService


def get_tobacco_service(db:Session = Depends(get_db_session)) -> TobaccoService:
    repository = TobaccoRepository(db)
    service = TobaccoService(repository)
    return service
