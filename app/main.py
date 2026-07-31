from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from app.core.responses import ApiResponse
from app.core.security import token_verifier
from app.domains.tobacco_conference.router import TobaccoConferenceRouter
from app.domains.tobacco.router import TobaccoRouter
from app.domains.users.router import UserRouter
from app.domains.auth.router import AuthRouter
from app.domains.tobacco_weight.api.tobacco_weight_router import TobaccoWeightRouter
from fastapi.responses import JSONResponse
from app.database import db


class App:
    def __init__(self):        
        self.app = FastAPI()
        self._add_middlewares()
        self._initiate_routers()
        self._include_routers()


        db.Base.metadata.create_all(db.engine)

        @self.app.exception_handler(HTTPException)
        async def http_exception_handler(request: Request, exc: HTTPException):
            print(exc)
            return JSONResponse(
                status_code= exc.status_code,
                content= {
                    "success": False,
                    "message": exc.detail,
                    "data": {"status_code": exc.status_code}
                }
            )
        
        @self.app.exception_handler(Exception)
        async def generic_exception_handler(request: Request, exc: Exception):
            print(exc)
            return JSONResponse(
                status_code=500,
                content= {
                    "success": False,
                    "message": "Internal_Error!",
                    "data": {"status_code": 500}
                }
            )

        @self.app.get("/")
        def welcome(user = Depends(token_verifier)):
            return ApiResponse(message="Welcome to api!", success=True)

    def _add_middlewares(self):
        self.app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
    
    def _initiate_routers(self):
        self.user = UserRouter()
        self.auth = AuthRouter()
        self.tobacco = TobaccoRouter()
        self.tobacco_conference = TobaccoConferenceRouter()
        self.tobacco_weight = TobaccoWeightRouter()

    def _include_routers(self):
        self.app.include_router(self.user.router, prefix="/user")
        self.app.include_router(self.auth.router, prefix="/auth")
        self.app.include_router(self.tobacco.router, prefix="/tobacco")
        self.app.include_router(self.tobacco_conference.router, prefix="/tobacco_conference")
        self.app.include_router(self.tobacco_weight.router, prefix="/tobacco_weight")



app = App().app
