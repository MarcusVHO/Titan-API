from fastapi import Depends
from sqlalchemy.orm import Session

from app.database import get_db_session
from .repository import TobaccoConferenceRepository
from .service import TobaccoConferenceService
from app.domains.tobacco.repository import TobaccoRepository

def get_tobacco_conference_service(db:Session = Depends(get_db_session)) -> TobaccoConferenceService:
    repository = TobaccoConferenceRepository(db)
    tobacco_repository = TobaccoRepository(db)
    service = TobaccoConferenceService(repository, tobacco_repository)
    return service