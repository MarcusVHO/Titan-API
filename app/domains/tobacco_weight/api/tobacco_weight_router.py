from fastapi import APIRouter
from fastapi.params import Depends

from app.core.responses import ApiResponse
from app.core.security import token_verifier, check_role
from ..depends.tobacco_weight_depends import get_tobacco_create_service, get_tobacco_list_service, \
    get_tobacco_delete_service
from ..service.create_tobacco_weight_service import CreateTobaccoWeightService
from ..service.delete_tobacco_weight_service import DeleteTobaccoWeightService
from ..service.list_tobacco_weight_service import ListTobaccoWeightService


class TobaccoWeightRouter:
    def __init__(self):
        self.__router = APIRouter()
        self._add_routes_in_router()

    @property
    def router(self):
        return self.__router

    def _add_routes_in_router(self):
        self.__router.add_api_route("/", self.create, methods=["POST"])
        self.__router.add_api_route("/", self.list , methods=["GET"])
        self.__router.add_api_route("/", self.delete , methods=["DELETE"])


    @staticmethod
    async def create(
            material:str,
            wight:int,
            service:CreateTobaccoWeightService = Depends(get_tobacco_create_service),
            user = Depends(token_verifier)
        ):

        check_role(user, admin=True, checker=True)
        service.create(material, wight, user)

        return ApiResponse(
            success=True,
            message="Items Processed!",

        )

    @staticmethod
    async def list(
            material:str | None = None,
            service:ListTobaccoWeightService = Depends(get_tobacco_list_service),
            user = Depends(token_verifier)
        ):
        check_role(user, admin=True, checker=True)

        response = service.list(material)

        return ApiResponse(
            success=True,
            message="Items listed!",
            data=response,
        )

    @staticmethod
    async def delete(
            material_id:int,
            service:DeleteTobaccoWeightService = Depends(get_tobacco_delete_service),
            user = Depends(token_verifier)
    ):
        check_role(user, admin=True, checker=True)

        service.delete(material_id)

        return ApiResponse(
            success=True,
            message="Item deleted!",
        )
