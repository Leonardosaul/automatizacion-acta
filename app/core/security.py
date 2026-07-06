from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from itsdangerous import BadSignature, URLSafeSerializer

from app.core.config import get_settings

password_hasher = PasswordHasher()

settings = get_settings()

session_serializer = URLSafeSerializer(
    secret_key=settings.session_secret_key,
    salt="auth-session"
)

def verify_password(plain_password: str, password_hash: str) -> bool:
    try:
        return password_hasher.verify(password_hash, plain_password)
    except VerifyMismatchError:
        return False
    
def create_session(username: str) -> str:
    return session_serializer.dumps({ "username": username })

def verify_session(session_token: str) -> dict | None:
    try:
        return session_serializer.loads(session_token)
    except BadSignature:
        return None