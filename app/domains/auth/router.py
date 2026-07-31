from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from .depends import get_auth_service
from .schemas import User
from .service import AuthService


class AuthRouter:
    def __init__(self):
        self.__router = APIRouter()
        self._add_routes_in_router()
    
    @property
    def router(self):
        return self.__router
    
    def _add_routes_in_router(self):
        self.router.add_api_route("/login", self.user_login, methods=["POST"])

    def user_login(
            self, 
            login_request_form:OAuth2PasswordRequestForm = Depends(), 
            service:AuthService = Depends(get_auth_service)
        ):
        user = User(
            oneid=login_request_form.username,
            password=login_request_form.password
        )
        response = service.user_login(user)
        return response
        