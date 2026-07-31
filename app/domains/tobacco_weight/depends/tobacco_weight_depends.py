from fastapi import Depends
from sqlalchemy.orm import Session

from app.database import get_db_session
from app.domains.tobacco_weight.repositories.tobacco_weight_repository import TobaccoWeightRepository
from app.domains.tobacco_weight.service.create_tobacco_weight_service import CreateTobaccoWeightService
from app.domains.tobacco_weight.service.delete_tobacco_weight_service import DeleteTobaccoWeightService
from app.domains.tobacco_weight.service.list_tobacco_weight_service import ListTobaccoWeightService


def get_tobacco_create_service(db:Session = Depends(get_db_session)) -> CreateTobaccoWeightService:
    repository = TobaccoWeightRepository(db)
    service = CreateTobaccoWeightService(repository)
    return service

def get_tobacco_list_service(db:Session = Depends(get_db_session)) -> ListTobaccoWeightService:
    repository = TobaccoWeightRepository(db)
    service = ListTobaccoWeightService(repository)
    return service

def get_tobacco_delete_service(db:Session = Depends(get_db_session)) -> DeleteTobaccoWeightService:
    repository = TobaccoWeightRepository(db)
    service = DeleteTobaccoWeightService(repository)
    return service