from __future__ import annotations

import hashlib
import secrets
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from storage import load_json, save_json


USERS_FILE = "users.json"


def _hash_password(password: str, salt: str) -> str:
    return hashlib.sha256((salt + password).encode("utf-8")).hexdigest()


@dataclass
class AuthResult:
    ok: bool
    message: str
    username: Optional[str] = None
    is_admin: bool = False


class UserManager:
    """
    Manages user registration and login.

    Data format (users.json): list of dicts
    [
      {"username": "...", "password_hash": "...", "salt": "...", "is_admin": 0/1}
    ]
    """

    def __init__(self) -> None:
        self._users: List[Dict] = load_json(USERS_FILE, default=[])

        # Ensure list type (graceful recovery if file got wrong shape)
        if not isinstance(self._users, list):
            self._users = []

    def _save(self) -> None:
        save_json(USERS_FILE, self._users)

    def _find_user(self, username: str) -> Optional[Dict]:
        for u in self._users:
            if u.get("username") == username:
                return u
        return None

    @staticmethod
    def validate_username(username: str) -> Tuple[bool, str]:
        username = username.strip()
        if not username:
            return False, "Username cannot be empty."
        if " " in username:
            return False, "Username cannot contain spaces."
        if len(username) < 3:
            return False, "Username must be at least 3 characters."
        return True, ""

    @staticmethod
    def validate_password(password: str) -> Tuple[bool, str]:
        if len(password) < 6:
            return False, "Password must be at least 6 characters."
        return True, ""

    def register(self, username: str, password: str) -> AuthResult:
        username = username.strip()

        ok, msg = self.validate_username(username)
        if not ok:
            return AuthResult(False, msg)

        ok, msg = self.validate_password(password)
        if not ok:
            return AuthResult(False, msg)

        if self._find_user(username) is not None:
            return AuthResult(False, "Username already exists. Try another one.")

        salt = secrets.token_hex(8)
        pw_hash = _hash_password(password, salt)
        is_admin = 1 if username.startswith("admin_") else 0

        self._users.append(
            {
                "username": username,
                "password_hash": pw_hash,
                "salt": salt,
                "is_admin": is_admin,
            }
        )
        self._save()
        return AuthResult(True, "Registration successful!", username=username, is_admin=bool(is_admin))

    def login(self, username: str, password: str) -> AuthResult:
        username = username.strip()
        user = self._find_user(username)
        if user is None:
            return AuthResult(False, "Invalid username or password.")

        salt = user.get("salt", "")
        expected = user.get("password_hash", "")
        if not salt or not expected:
            # If file was edited and password fields missing
            return AuthResult(False, "User data is corrupted. Please re-register this user.")

        if _hash_password(password, salt) != expected:
            return AuthResult(False, "Invalid username or password.")

        is_admin = bool(user.get("is_admin", 0))
        return AuthResult(True, "Login successful!", username=username, is_admin=is_admin)
