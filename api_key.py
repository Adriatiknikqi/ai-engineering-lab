from datetime import datetime

from sqlalchemy import (
    Boolean,
    ForeignKey,
    Unicode,
    text
)
from sqlalchemy.dialects.mssql import BINARY, DATETIME2
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base
from user import User


class ApiKey(Base):

    __tablename__ = "api_keys"

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        index=True
    )

    name: Mapped[str] = mapped_column(
        Unicode(100)
    )

    key_hash: Mapped[bytes] = mapped_column(
        BINARY(32),
        unique=True
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        server_default=text("1")
    )

    created_at: Mapped[datetime] = mapped_column(
        DATETIME2,
        server_default=text("SYSUTCDATETIME()")
    )

    expires_at: Mapped[datetime | None] = mapped_column(
        DATETIME2,
        nullable=True
    )

    last_used_at: Mapped[datetime | None] = mapped_column(
        DATETIME2,
        nullable=True
    )

    user: Mapped[User] = relationship()