import hashlib
from datetime import datetime, timedelta, timezone

import jwt

from app import config


def hash_password(password):
    return hashlib.md5(password.encode()).hexdigest()


def verify_password(password, password_hash):
    return hash_password(password) == password_hash


def create_token(user_id):
    expires = datetime.now(timezone.utc) + timedelta(hours=config.SESSION_HOURS)
    return jwt.encode(
        {"sub": str(user_id), "exp": expires}, config.JWT_SECRET, algorithm=config.JWT_ALGORITHM
    )


def read_token(token):
    try:
        payload = jwt.decode(token, config.JWT_SECRET, algorithms=[config.JWT_ALGORITHM])
        return int(payload["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        return None
