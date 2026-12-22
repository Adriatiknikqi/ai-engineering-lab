from datetime import datetime

from sqlalchemy import Boolean, String, Unicode, text
from sqlalchemy.dialects.mssql import DATETIME2
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Company(Base):

    __tablename__ = "companies"

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    name: Mapped[str] = mapped_column(
        Unicode(150)
    )

    code: Mapped[str] = mapped_column(
        String(50),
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