from sqlalchemy import or_
from sqlalchemy.orm import Session
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from .model import UsersModel

class UserRepository():
    def __init__(self, session:Session):
        super().__init__()
        self.users = UsersModel
        self.session = session


        
    def create_user_ind_db(self, name, oneid, role, password):
        try: 
            new_user = self.users(
                name=name, 
                oneid=oneid,
                role=role,
                password=password
            )
            self.session.add(new_user)
            self.session.commit()
            self.session.refresh(new_user)
            return new_user
        
        except IntegrityError:
            raise HTTPException(status_code=409, detail="User already exists!")

        except SQLAlchemyError:
            raise HTTPException(
                status_code=500,
                detail="Database error while save login data!"
            )



    def get_user_in_db(self, oneid=None, id=None):
        try:
            return self.session.query(self.users).filter(
                or_(
                    self.users.id == id,
                    self.users.oneid == oneid
                )
            ).first()

        except SQLAlchemyError:
            raise HTTPException(
                status_code=500,
                detail="Database error while save login data!"
            )


    def get_users_in_db(self):
        try:
            users =  self.session.query(self.users).all()
            if not users:
                return []

            users_list = []
            for user in users:
                users_list.append({
                    "id":user.id,
                    "oneid":user.oneid,
                    "name":user.name,
                    "role":user.role,
                    "active":user.active,
                    "created_ad":user.created_time
                })
            return users_list

        except SQLAlchemyError:
            raise HTTPException(
                status_code=500,
                detail="Database error while save login data!"
            )


    def delete_user_in_db(self, user_id, current_user):
        try:
            user = self.session.query(self.users).filter_by(id=user_id).first()

            if not user:
                raise HTTPException(
                    status_code=404,
                    detail="User not found!"
                )

            if user.role == "owner":
                raise HTTPException(
                    status_code=402,
                    detail="This user cant remove!"
                )

            if user.id == current_user.id:
                raise HTTPException(
                    status_code=402,
                    detail="You dont self remove!"
                )

            user.active = False
            self.session.commit()

        except SQLAlchemyError:
            raise HTTPException(
                status_code=500,
                detail="Database error while deactivate user data!"
            )


    def activate_user_in_db(self, user_id):
        try:
            user = self.session.query(self.users).filter_by(id=user_id).first()

            if not user:
                raise HTTPException(
                    status_code=404,
                    detail="User not found!"
                )

            if user.role == "owner":
                raise HTTPException(
                    status_code=402,
                    detail="This user cant remove!"
                )


            user.active = True
            self.session.commit()

        except SQLAlchemyError:
            raise HTTPException(
                status_code=500,
                detail="Database error while delete user data!"
            )

    def save_new_password(self, user_id: int, password: str):
        user = self.session.query(self.users).filter_by(id=user_id).first()

        if user is None:
            raise HTTPException(
                status_code=404,
                detail="User not found."
            )

        if user.role == "owner":
            raise HTTPException(
                status_code=403,
                detail="Owner password cannot be changed."
            )

        user.password = password

        self.session.commit()
        self.session.refresh(user)

        return user