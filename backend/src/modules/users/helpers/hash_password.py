from argon2 import PasswordHasher

ph = PasswordHasher()


def hash_password(password: str):
    password_hashed = ph.hash(password)
    return password_hashed


def verify_password(password: str, password_hashed: str):
    return ph.verify(password_hashed, password)
