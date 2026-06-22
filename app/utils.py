try:
    from passlib.context import CryptContext
    _HAS_PASSLIB = True
except Exception:
    _HAS_PASSLIB = False

try:
    from jose import jwt
    _HAS_JOSE = True
except Exception:
    _HAS_JOSE = False
    import base64
    import json
    import hmac
    import hashlib
    import time

    def _b64url_encode(data: bytes) -> bytes:
        return base64.urlsafe_b64encode(data).rstrip(b"=")

    def _b64url_decode(data: str) -> bytes:
        rem = len(data) % 4
        if rem:
            data += "=" * (4 - rem)
        return base64.urlsafe_b64decode(data.encode())

    class jwt:
        @staticmethod
        def encode(payload: dict, key: str, algorithm: str = "HS256") -> str:
            header = {"alg": algorithm, "typ": "JWT"}
            header_b = _b64url_encode(json.dumps(header, separators=(",", ":")).encode())
            payload_b = _b64url_encode(json.dumps(payload, separators=(",", ":")).encode())
            signing_input = header_b + b"." + payload_b
            sig = hmac.new(key.encode(), signing_input, hashlib.sha256).digest()
            return (signing_input + b"." + _b64url_encode(sig)).decode()

        @staticmethod
        def decode(token: str, key: str, algorithms=None):
            try:
                header_b, payload_b, sig_b = token.split(".")
                signing_input = (header_b + "." + payload_b).encode()
                sig = _b64url_decode(sig_b)
                expected = hmac.new(key.encode(), signing_input, hashlib.sha256).digest()
                if not hmac.compare_digest(sig, expected):
                    raise Exception("Invalid signature")
                payload = json.loads(_b64url_decode(payload_b))
                # verify exp if present
                exp = payload.get("exp")
                if exp and int(time.time()) > int(exp):
                    raise Exception("Token has expired")
                return payload
            except Exception as e:
                raise
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("JWT_SECRET_KEY")
REFRESH_SECRET_KEY = os.getenv("JWT_REFRESH_SECRET_KEY")
ALGORITHM = "HS256"

if _HAS_PASSLIB:
    pwd_context = CryptContext(
        schemes=["bcrypt"],
        deprecated="auto"
    )

    def get_hashed_password(password):
        return pwd_context.hash(password)

    def verify_password(password, hashed):
        return pwd_context.verify(password, hashed)
else:
    # Fallback simple PBKDF2-based hashing if passlib isn't installed.
    import hashlib
    import binascii
    import os
    import hmac

    def get_hashed_password(password):
        salt = os.urandom(16)
        dk = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 100000)
        return binascii.hexlify(salt).decode() + "$" + binascii.hexlify(dk).decode()

    def verify_password(password, hashed):
        try:
            salt_hex, dk_hex = hashed.split("$")
            salt = binascii.unhexlify(salt_hex)
            dk = binascii.unhexlify(dk_hex)
            new_dk = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 100000)
            return hmac.compare_digest(new_dk, dk)
        except Exception:
            return False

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