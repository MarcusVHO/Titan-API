from fastapi import APIRouter, Depends, HTTPException
from app.core.responses import ApiResponse
from app.core.security import token_verifier, check_role
from .depends import get_users_service
from .schemas import UserSchema, ResetPasswordRequest
from .service import UserService


class UserRouter:
    def __init__(self):
        self.__router = APIRouter()
        self._add_routes_in_router()

    @property
    def router(self):
        return self.__router

    def _add_routes_in_router(self):
        self.__router.add_api_route("", self.register, methods=["POST"])
        self.__router.add_api_route("", self.get, methods=["GET"])
        self.__router.add_api_route("", self.delete, methods=["DELETE"])
        self.__router.add_api_route("/activate", self.active, methods=["PATCH"])
        self.__router.add_api_route("/reset-password", self.reset_password, methods=["POST"])

    @staticmethod
    def register(
            data:UserSchema,
            service = Depends(get_users_service), 
            user = Depends(token_verifier)
        ):
        check_role(user, admin=True)
        response = service.create_user(data)
        return ApiResponse(
            success=True,
            message="User registered!",
            data = response
        )

    @staticmethod
    def get (
            service:UserService = Depends(get_users_service),
            user = Depends(token_verifier)
        ):
        check_role(user, admin=True)
        response = service.list_users()
        return ApiResponse(
            success=True,
            message="User listed!",
            data=response
        )

    @staticmethod
    def delete (
            user_id:int,
            service: UserService = Depends(get_users_service),
            user=Depends(token_verifier),
        ):
        check_role(user, admin=True)

        service.delete_user(user_id, user)

        return ApiResponse(
            success=True,
            message="User deactivated!",
        )

    @staticmethod
    def active(
            user_id:int,
            service: UserService = Depends(get_users_service),
            user=Depends(token_verifier),
    ):
        check_role(user, admin=True)

        service.activate_user(user_id)

        return ApiResponse(
            success=True,
            message="User activated!",
        )

    @staticmethod
    def reset_password(
            data:ResetPasswordRequest,
            service: UserService = Depends(get_users_service),
            user=Depends(token_verifier)
    ):
        check_role(user, admin=True)
        service.reset_password(data)


