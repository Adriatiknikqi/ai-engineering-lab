from datetime import datetime

from sqlalchemy import (
    Boolean,
    ForeignKey,
    String,
    Unicode,
    UniqueConstraint,
    text
)
from sqlalchemy.dialects.mssql import DATETIME2
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base
from company import Company


class Role(Base):

    __tablename__ = "roles"

    __table_args__ = (
        UniqueConstraint(
            "company_id",
            "code",
            name="uq_roles_company_code"
        ),
        UniqueConstraint(
            "company_id",
            "id",
            name="uq_roles_company_id"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    company_id: Mapped[int] = mapped_column(
        ForeignKey("companies.id")
    )

    name: Mapped[str] = mapped_column(
        Unicode(100)
    )

    code: Mapped[str] = mapped_column(
        String(50)
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        server_default=text("1")
    )

    created_at: Mapped[datetime] = mapped_column(
        DATETIME2,
        server_default=text("SYSUTCDATETIME()")
    )

    company: Mapped[Company] = relationship()