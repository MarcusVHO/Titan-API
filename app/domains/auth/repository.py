from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from app.domains.auth.model import AuthModel

class AuthRepository:
    def __init__(self, session:Session):
        self.session = session
        self.auth = AuthModel

    def save_token_in_db(self, token:str, id:int):
        try:
            user_have_token = self.session.query(self.auth).filter_by(id_user=id).first()

            if not user_have_token:
                object_auth = self.auth(token=token, id_user=id)

                self.session.add(object_auth)
                self.session.commit()
                return

            user_have_token.token = token
            self.session.commit()
            self.session.refresh(user_have_token)

        except SQLAlchemyError:
            raise HTTPException(
                status_code=500,
                detail="Database error while save login data!"
            )


    
    def get_token_user_in_db(self, id:int):
        try:
            object_auth = self.session.query(self.auth).filter_by(id_user=id).first()
            return object_auth

        except SQLAlchemyError:
            raise HTTPException(
                status_code=500,
                detail="Database error while save login data!"
            )

    def remove_token_in_db(self, user_id:int):
        try:
            auth_instance = self.session.query(self.auth).filter_by(id_user=user_id).first()

            if not auth_instance:
                return

            auth_instance.token = None
            auth_instance.last_movement = None
            self.session.commit()
            self.session.refresh(auth_instance)


        except SQLAlchemyError:
            raise HTTPException(
                status_code=500,
                detail="Database error while save login data!"
            )

    def update_last_movent_in_db(self, user_id:int):
        try:
            auth_instance = self.session.query(self.auth).filter_by(id_user=user_id).first()

            if not auth_instance:
                return

            auth_instance.last_movement = datetime.now(timezone.utc)
            self.session.commit()
            self.session.refresh(auth_instance)


        except SQLAlchemyError:
            raise HTTPException(
                status_code=500,
                detail="Database error while save login data!"
            )

