
import re
from pydantic import BaseModel, field_validator


class UserSchema(BaseModel):
    name:str
    oneid: int
    password: str
    role:str

    @field_validator("password")
    def validate_password(cls, value: str) -> str:
        pattern = (
            r"^(?=.*[a-z])"  # minúscula
            r"(?=.*[A-Z])"  # maiúscula
            r"(?=.*\d)"  # número
            r"(?=.*[@$!%*?&._#\-])"  # caractere especial
            r"[A-Za-z\d@$!%*?&._#\-]{8,}$"
        )

        if not re.fullmatch(pattern, value):
            raise ValueError(
                "Password must contain at least 8 characters, one uppercase letter, "
                "one lowercase letter, one number and one special character."
            )

        return value
    
    @field_validator("oneid")
    def validate_oneid(cls, value):
        if not len(str(value)) == 8:
            raise ValueError("Oneid format invalid!")
        return value
    
    @field_validator("role")
    def validate_role(cls, value):
        if not value in ["owner", "admin", "checker"]:
            raise ValueError("Role invalid!")
        return value
    
    @field_validator("name")
    def validate_name(cls, value):
        list_name = value.split()
        if len(list_name) <2:
            raise ValueError("Name very short!")
        return value.title()

class ResetPasswordRequest(BaseModel):
    user_id:int
    password:str

    @field_validator("password")
    def validate_password(cls, value: str) -> str:
        pattern = (
            r"^(?=.*[a-z])"  # minúscula
            r"(?=.*[A-Z])"  # maiúscula
            r"(?=.*\d)"  # número
            r"(?=.*[@$!%*?&._#\-])"  # caractere especial
            r"[A-Za-z\d@$!%*?&._#\-]{8,}$"
        )

        if not re.fullmatch(pattern, value):
            raise ValueError(
                "Password must contain at least 8 characters, one uppercase letter, "
                "one lowercase letter, one number and one special character."
            )

        return value