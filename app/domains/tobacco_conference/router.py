from fastapi import APIRouter, Depends

from .depends import get_tobacco_conference_service
from .service import TobaccoConferenceService
from app.core.responses import ApiResponse
from app.core.security import token_verifier


class TobaccoConferenceRouter:
    def __init__(self):
        self.__router = APIRouter()
        self._add_routes_in_router()

    @property
    def router(self):
        return self.__router

    def _add_routes_in_router(self):
        self.__router.add_api_route("/get_data_for_conference", self.get_data_for_conference, methods=["GET"])
        self.__router.add_api_route("/check_item", self.check_item, methods=["POST"])

    @staticmethod
    def get_data_for_conference(
            order:int,
            service:TobaccoConferenceService = Depends(get_tobacco_conference_service),
            user = Depends(token_verifier)
        ):
        response = service.get_data_for_conference(order, user)
        return ApiResponse(
            success=True,
            message="Order data obtained!",
            data=response
        )

    @staticmethod
    def check_item(
            order:int,
            check_text:str,
            service: TobaccoConferenceService = Depends(get_tobacco_conference_service),
            user = Depends(token_verifier)

    ):
        response = service.check_item(order, check_text, user)
        return ApiResponse(
            success=True,
            message="Order data obtained!",
            data=response
        )
