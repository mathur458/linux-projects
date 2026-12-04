"""Simple, functional user login verification module."""

import hashlib
import hmac


def _hash_password(password: str, salt: str = "git_assign4_salt") -> str:
    """Return a SHA-256 digest for a password with salt."""
    return hashlib.sha256(f"{salt}:{password}".encode("utf-8")).hexdigest()


# Demo user store using pre-hashed credentials (no plaintext passwords stored)
USER_CREDENTIALS = {
    "deeya": _hash_password("campus2026"),
    "admin": _hash_password("secure_pass"),
}


def authenticate(username: str, password: str) -> bool:
    """Validate username and password against stored SHA-256 hashes."""
    if not isinstance(username, str) or not isinstance(password, str):
        return False
    clean_user = username.strip()
    if not clean_user or not password:
        return False

    expected_hash = USER_CREDENTIALS.get(clean_user)
    if expected_hash is None:
        return False

    candidate_hash = _hash_password(password)
    return hmac.compare_digest(candidate_hash, expected_hash)


def login_prompt(username: str, password: str) -> str:
    """Return a user-friendly authentication message."""
    if authenticate(username, password):
        return f"Login successful for user '{username.strip()}'."
    return f"Login failed for user '{username.strip() or '<empty>'}': invalid credentials."


if __name__ == "__main__":
    print(login_prompt("deeya", "campus2026"))
    print(login_prompt("deeya", "wrong_pass"))
