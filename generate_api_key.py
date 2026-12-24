import hashlib
import secrets

from datetime import datetime, timedelta, timezone

from sqlalchemy import select, true

from database import SessionLocal
from company import Company
from role import Role
from user import User
from api_key import ApiKey


def generate_raw_key() -> str:
    return "aika_" + secrets.token_urlsafe(32)


def hash_api_key(raw_key: str) -> bytes:
    return hashlib.sha256(raw_key.encode("utf-8")).digest()


def create_api_key(
    company_code: str,
    email: str,
    key_name: str,
    expiration_days: int = 90
) -> str:

    if not key_name.strip() or len(key_name) > 100:
        raise ValueError("Invalid API key name.")

    if expiration_days <= 0:
        raise ValueError("Expiration days must be positive.")

    with SessionLocal() as session:

        try:
            user = session.scalars(
                select(User)
                .join(User.company)
                .join(User.role)
                .where(
                    Company.code == company_code,
                    Company.is_active == true(),
                    User.email == email,
                    User.is_active == true(),
                    Role.is_active == true()
                )
            ).one_or_none()

            if user is None:
                raise ValueError(
                    "User not found or access is disabled."
                )

            # Generate a secure random API key
            raw_key = generate_raw_key()

            # Hash the API key before storing it
            key_hash = hash_api_key(raw_key)

            # SQL Server DATETIME2 stores UTC without timezone info
            now = datetime.now(timezone.utc).replace(tzinfo=None)

            api_key = ApiKey(
                user_id=user.id,
                name=key_name.strip(),
                key_hash=key_hash,
                expires_at=now + timedelta(days=expiration_days)
            )

            session.add(api_key)
            session.commit()

            return raw_key

        except Exception:
            session.rollback()
            raise


if __name__ == "__main__":

    company_code = input("Company code: ").strip()
    email = input("Employee email: ").strip()
    key_name = input("API key name: ").strip()

    try:
        raw_key = create_api_key(
            company_code=company_code,
            email=email,
            key_name=key_name
        )

        print("\nAPI key created successfully!")
        print("Save this key securely. It will only be displayed once.")
        print("\nAPI Key:", raw_key)

    except ValueError as error:
        print("Error:", error)