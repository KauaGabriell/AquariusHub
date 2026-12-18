import hashlib
import secrets


def generate_token():
    token = secrets.token_urlsafe(32)
    token_hash = hash_token(token)
    return {"token": token, "token_hash": token_hash}


def hash_token(token: str):
    token_hashed = hashlib.sha256(token.encode()).hexdigest()
    return token_hashed
