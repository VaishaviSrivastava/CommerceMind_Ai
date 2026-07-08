from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database.models import User

try:
    import bcrypt
except ImportError:  # pragma: no cover - depends on environment installation.
    bcrypt = None


EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class AuthError(Exception):
    def __init__(self, message: str, messages: list[str] | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.messages = messages or [message]


class ValidationError(AuthError):
    pass


class AuthenticationError(AuthError):
    pass


class AuthorizationError(AuthError):
    pass


class DependencyError(AuthError):
    pass


@dataclass(slots=True)
class AuthResult:
    message: str
    user: dict[str, Any]
    session: dict[str, Any]


class AuthService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def register_user(
        self,
        *,
        email: str,
        password: str,
        confirm_password: str | None = None,
        full_name: str | None = None,
        phone: str | None = None,
        age_group: str | None = None,
        gender_optional: str | None = None,
        city: str | None = None,
        country: str | None = None,
        remember_me: bool = False,
    ) -> AuthResult:
        normalized_email = self.normalize_email(email)
        self.validate_registration_input(
            email=normalized_email,
            password=password,
            confirm_password=confirm_password,
            phone=phone,
            city=city,
            country=country,
        )

        if self.get_user_by_email(normalized_email):
            raise ValidationError(
                "A user with this email already exists.",
                ["A user with this email already exists."],
            )

        user = User(
            email=normalized_email,
            full_name=self.normalize_full_name(full_name),
            password_hash=self.hash_password(password),
            phone=(phone or "").strip() or None,
            age_group=(age_group or "").strip() or None,
            gender_optional=(gender_optional or "").strip() or None,
            city=(city or "").strip() or None,
            country=(country or "").strip() or None,
            preferred_categories=None,
            price_sensitivity=None,
            is_active=True,
        )
        self.db.add(user)
        from uuid import uuid4

        user.active_cart_id = (
            f"streamlit-cart-{user.id}-{uuid4().hex[:12]}"
        )

        self.db.commit()
        self.db.refresh(user)

        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise ValidationError(
                "A user with this email already exists.",
                ["A user with this email already exists."],
            ) from None

        self.db.refresh(user)
        return AuthResult(
            message="Account created successfully.",
            user=self.serialize_user(user),
            session=self.create_session_payload(user, remember_me=remember_me),
        )

    def authenticate_user(
        self,
        *,
        email: str,
        password: str,
        remember_me: bool = False,
    ) -> AuthResult:
        normalized_email = self.normalize_email(email)
        if not normalized_email:
            raise ValidationError("Email is required.", ["Email is required."])
        if not password:
            raise ValidationError("Password is required.", ["Password is required."])

        user = self.get_user_by_email(normalized_email)
        if not user or not user.password_hash or not self.verify_password(password, user.password_hash):
            raise AuthenticationError(
                "Invalid email or password.",
                ["Invalid email or password."],
            )

        if not user.is_active:
            raise AuthorizationError(
                "This account has been disabled.",
                ["This account has been disabled."],
            )

        return AuthResult(
            message="Signed in successfully.",
            user=self.serialize_user(user),
            session=self.create_session_payload(user, remember_me=remember_me),
        )

    def get_user_by_id(self, user_id: int) -> User | None:
        return self.db.get(User, user_id)

    def get_user_by_email(self, email: str) -> User | None:
        normalized_email = self.normalize_email(email)
        if not normalized_email:
            return None

        statement = select(User).where(func.lower(User.email) == normalized_email.lower())
        return self.db.scalar(statement)

    def serialize_user(self, user: User) -> dict[str, Any]:
        return {
            "user_id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "phone": user.phone,
            "age_group": user.age_group,
            "gender": user.gender_optional,
            "city": user.city,
            "country": user.country,
            "preferred_categories": user.preferred_categories,
            "price_sensitivity": user.price_sensitivity,
            "is_active": user.is_active,
            "created_at": user.created_at.isoformat() if user.created_at else None,
            "active_cart_id": user.active_cart_id,
        }

    def create_session_payload(self, user: User, *, remember_me: bool = False) -> dict[str, Any]:
        issued_at = datetime.now(timezone.utc).isoformat()
        return {
            "user_id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "remember_me": bool(remember_me),
            "issued_at": issued_at,
        }

    def validate_registration_input(
        self,
        *,
        email: str,
        password: str,
        confirm_password: str | None,
        phone: str |None,
        city: str | None,
        country: str | None,
    ) -> None:
        errors: list[str] = []

        if not email:
            errors.append("Email is required.")
        elif not EMAIL_PATTERN.fullmatch(email):
            errors.append("Enter a valid email address.")

        if not password:
            errors.append("Password is required.")
        else:
            errors.extend(self.validate_password(password))

        if confirm_password is not None and password != confirm_password:
            errors.append("Passwords do not match.")

        if not phone or len(phone.strip()) < 10:
            errors.append("Enter a valid phone number.")

        if not city or not city.strip():
            errors.append("City is required.")

        if not country or not country.strip():
            errors.append("Country is required.")
 
        if errors:
            raise ValidationError("Registration validation failed.", errors)

    def validate_password(self, password: str) -> list[str]:
        errors: list[str] = []

        if len(password) < 8:
            errors.append("Password must be at least 8 characters long.")
        if not re.search(r"[A-Z]", password):
            errors.append("Password must include at least one uppercase letter.")
        if not re.search(r"[a-z]", password):
            errors.append("Password must include at least one lowercase letter.")
        if not re.search(r"\d", password):
            errors.append("Password must include at least one number.")
        if not re.search(r"[^A-Za-z0-9]", password):
            errors.append("Password must include at least one special character.")

        return errors

    def hash_password(self, password: str) -> str:
        bcrypt_module = self._require_bcrypt()
        salt = bcrypt_module.gensalt(rounds=12)
        return bcrypt_module.hashpw(password.encode("utf-8"), salt).decode("utf-8")

    def verify_password(self, password: str, password_hash: str) -> bool:
        bcrypt_module = self._require_bcrypt()

        try:
            return bcrypt_module.checkpw(
                password.encode("utf-8"),
                password_hash.encode("utf-8"),
            )
        except ValueError:
            return False

    def normalize_email(self, email: str | None) -> str:
        return (email or "").strip().lower()

    def normalize_full_name(self, full_name: str | None) -> str | None:
        cleaned_name = (full_name or "").strip()
        return cleaned_name or None

    def _require_bcrypt(self) -> Any:
        if bcrypt is None:
            raise DependencyError(
                "The bcrypt package is required for authentication.",
                ["Install the `bcrypt` package to enable password hashing and login verification."],
            )
        return bcrypt
