from app.core.config import get_settings
from app.core.security import verify_password

settings = get_settings()

def authenticate_user(username: str, password: str) -> bool:
    if username != settings.app_user:
        return False
    
    return verify_password(plain_password=password, password_hash=settings.app_password_hash)