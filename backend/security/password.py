
from argon2 import PasswordHasher
from argon2.exceptions import (
    VerificationError,
    InvalidHashError
)


password_hasher = PasswordHasher()


def hash_password(password: str) -> str:

    return password_hasher.hash(password)


def verify_password(
    password: str,
    password_hash: str | None
) -> bool:

    if not password_hash:
        return False

    try:
        return password_hasher.verify(
            password_hash,
            password
        )

    except (VerificationError, InvalidHashError):
        return False


def needs_rehash(password_hash: str) -> bool:

    return password_hasher.check_needs_rehash(
        password_hash
    )
