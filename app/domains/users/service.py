import bcrypt
from fastapi import HTTPException

from .repository import UserRepository
from .schemas import UserSchema, ResetPasswordRequest


class UserService:
    def __init__(self, repository:UserRepository):
        self.repository = repository

    def create_user(self, data:UserSchema):
        name = data.name
        oneid = data.oneid
        role = data.role

        if role not in ["admin", "checker", "operator", "assistant"]:
            raise HTTPException(
                status_code=402,
                detail="You have not authorization for this execution or invalid role!"
            )

        password = self._hash_password(data.password)
        usuario = self.repository.create_user_ind_db(name, oneid, role, password)
        return usuario.id

    def _hash_password(self, password:str):
        hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
        return hashed

    def list_users(self):
        users = self.repository.get_users_in_db()
        return users

    def delete_user(self, user_id, current_user):
        self.repository.delete_user_in_db(user_id, current_user)
        return

    def activate_user(self, user_id):
        self.repository.activate_user_in_db(user_id)
        return

    def reset_password(self, data:ResetPasswordRequest):
        password = self._hash_password(data.password)
        self.repository.save_new_password(data.user_id, password)
        return
