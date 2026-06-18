from passlib.context import CryptContext
from jose import jwt
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("JWT_SECRET_KEY")
REFRESH_SECRET_KEY = os.getenv("JWT_REFRESH_SECRET_KEY")
ALGORITHM = "HS256"

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)

def get_hashed_password(password):
    return pwd_context.hash(password)

def verify_password(password, hashed):
    return pwd_context.verify(password, hashed)

def create_access_token(subject):
    expire = datetime.utcnow() + timedelta(minutes=30)

    return jwt.encode(
        {"sub": subject, "exp": expire},
        SECRET_KEY,
        algorithm=ALGORITHM
    )

def create_refresh_token(subject):
    expire = datetime.utcnow() + timedelta(days=7)

    return jwt.encode(
        {"sub": subject, "exp": expire},
        REFRESH_SECRET_KEY,
        algorithm=ALGORITHM
    )

def calculate_score(candidate, required):

    matched = set(candidate).intersection(
        set(required)
    )

    score = (
        len(matched) / len(required)
    ) * 100

    return round(score, 2), list(matched)