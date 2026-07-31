
from fastapi.security import OAuth2PasswordBearer
from fastapi import Depends, HTTPException
from app.domains.auth.depends import get_auth_service



oauth_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")



def token_verifier(
    service = Depends(get_auth_service),
    token = Depends(oauth_scheme)
):
    user = service.verify_token(token)
    return user

def check_role(user, admin=False, checker=False):

    if user.role == "owner":
        return

    if user.role == "admin" and admin == True:
        return

    if user.role == "checker" and checker == True:
        return

    raise HTTPException(status_code=402, detail="Unauthorized!")
    
