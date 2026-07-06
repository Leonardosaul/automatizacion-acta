from fastapi import APIRouter, HTTPException, Response, status

from app.core.security import create_session
from app.schema.auth_schema import LoginRequest, LoginResponse, LogoutResponse
from app.service.auth_service import authenticate_user

router = APIRouter(
    prefix="/api/auth",
    tags=["Autenticacion"]
)

@router.post("/login", response_model=LoginResponse)
def login(data: LoginRequest, response: Response) -> LoginResponse:
    is_authenticated = authenticate_user(
        username=data.username,
        password=data.password
    )

    if not is_authenticated:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales Invalidas"
        )
    
    session_token = create_session(username=data.username)

    response.set_cookie(
        key="session",
        value=session_token,
        httponly=True,
        samesite="lax",
        secure=False
    )

    return LoginResponse(message="Inicio de Sesión Exitoso")

@router.post("/logout", response_model=LogoutResponse)
def logout(response: Response) -> LogoutResponse:
    response.delete_cookie(
        key="session",
        httponly=True,
        samesite="lax",
        secure=False
    )

    return LogoutResponse(message="Sesión Cerrada Correctamente")