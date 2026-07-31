from typing import List
from fastapi import APIRouter, UploadFile, File, Depends

from app.core.responses import ApiResponse
from app.core.security import token_verifier, check_role
from .depends import get_tobacco_service
from .service.service import TobaccoService


class TobaccoRouter:
    def __init__(self):
        self.__router = APIRouter()
        self._add_routes_in_router()

    @property
    def router(self):
        return self.__router

    def _add_routes_in_router(self):
        self.__router.add_api_route("/insert_items", self.post_pdf_data, methods=["POST"])
        self.__router.add_api_route("/get_orders", self.get_orders, methods=["GET"])
        self.__router.add_api_route("/update_status", self.update_order_status, methods=["POST"])
        self.__router.add_api_route("/get_report", self.get_report, methods=["GET"])
        self.__router.add_api_route("/update_order", self.update_order, methods=["PUT"])


    @staticmethod
    async def post_pdf_data(
            item_type:str,
            archives: List[UploadFile] = File(...),
            user = Depends(token_verifier),
            service:TobaccoService = Depends(get_tobacco_service)
    ):
        check_role(user, admin=True, checker=True)
        response = await service.save_tobacco_order(archives, item_type, user)

        return ApiResponse(
                success=True,
                message="Items Processed!",
                data=response
        )

    @staticmethod
    async def update_order(
            order_number:int,
            archive:UploadFile,
            service:TobaccoService = Depends(get_tobacco_service),
            user = Depends(token_verifier)
    ):
        check_role(user, admin=True, checker=True)
        response = await service.update_tobacco_order(order_number, archive, user)

        return ApiResponse(
            success=True,
            message="Items Processed!",
            data=response
        )


    @staticmethod
    async def get_orders(
            order_number: str | None = None,
            order_type: str | None = None,
            order_create_date: str | None = None,
            service:TobaccoService = Depends(get_tobacco_service),
            user = Depends(token_verifier)
        ):

        response = await service.list_orders(order_number, order_type, order_create_date)

        return ApiResponse(
            success=True,
            message="Orders obtained!",
            data=response
        )


    @staticmethod
    async def update_order_status(
            order_number:int,
            new_status:str,
            observation:str,
            service:TobaccoService = Depends(get_tobacco_service),
            user = Depends(token_verifier)
        ):
        check_role(user, admin=True)

        service.update_order_status(order_number, new_status, user, observation)

        return ApiResponse(
            success=True,
            message="Orders status updated!",

        )

    @staticmethod
    async def get_report(
            order_number:int,
            service: TobaccoService = Depends(get_tobacco_service),
            user = Depends(token_verifier)
        ):
        check_role(user, admin=True)

        response = service.get_report_data(order_number)

        return ApiResponse(
            success=True,
            message="Report obtained!",
            data=response

        )
