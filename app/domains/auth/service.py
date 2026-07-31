
import bcrypt
from fastapi import HTTPException
from .repository import AuthRepository
from app.domains.users.repository import UserRepository
from .schemas import User, UserResponseSchema
from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError
from app.config import JWT_EXPIRE_HOURS, JWT_ALGORITHM, JWT_SECRET, LAST_MOVEMENT_LIMIT



class AuthService:
    def __init__(self, repository:AuthRepository, user_repository:UserRepository):
        self.repository = repository
        self.user_repository = user_repository  


    def user_login(self, user:User):
        user_on_db = self.user_repository.get_user_in_db(oneid=user.oneid)

        if not user_on_db or not user_on_db.active:
            raise HTTPException(
                status_code=401, 
                detail="Invalid user or password!"
            )
        
        if not bcrypt.checkpw(user.password.encode("utf-8"), user_on_db.password.encode("utf-8")):
            raise HTTPException(
                status_code=401, 
                detail="Invalid user or password!"
            )

        self.repository.update_last_movent_in_db(user_on_db.id)
        payload = self._create_payload(user_on_db.id, user_on_db.name, user_on_db.role)
        auth_data = self.generate_auth_data(payload)
        self.repository.save_token_in_db(auth_data["access_token"], user_on_db.id)
        return auth_data
    

    def verify_token(self, token):
        try:
            data = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])

            user_on_db = self.user_repository.get_user_in_db(id=data["id"])
            if not user_on_db or not user_on_db.active:
                raise HTTPException(
                    status_code=401, 
                    detail="Invalid access token!"
                )
            
            auth_data = self.repository.get_token_user_in_db(data["id"])
            if not auth_data or not auth_data.token == token:
                raise HTTPException(
                    status_code=401, 
                    detail="Invalid access token!"
                )


            if auth_data.last_movement:
                last_movent =  auth_data.last_movement.replace(tzinfo=timezone.utc)
                difference_time = int(((datetime.now(timezone.utc) - last_movent).total_seconds())/60)
                if difference_time > LAST_MOVEMENT_LIMIT:
                    self.repository.remove_token_in_db(data["id"])
                    raise HTTPException(
                        status_code=401,
                        detail="Invalid access token!"
                    )


            self.repository.update_last_movent_in_db(data["id"])
            user = UserResponseSchema(
                id=user_on_db.id,
                oneid=user_on_db.oneid,
                name=user_on_db.name,
                role=user_on_db.role,
                active=user_on_db.active
            )
            return user

        except JWTError:
            raise HTTPException(status_code=401, detail="Invalid access token!")


    def generate_auth_data(self, payload)->dict:
        exp = datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRE_HOURS)
        payload["exp"] =exp
        token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
        return {"access_token":token, "exp":exp.isoformat()} 

    @staticmethod
    def _create_payload(id, name, role):
        payload = {
            "id": id,
            "name": name,
            "role": role.upper(),
        }
        return payload