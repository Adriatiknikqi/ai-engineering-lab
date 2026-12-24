from datetime import datetime

from sqlalchemy import (
    Boolean,
    ForeignKey,
    ForeignKeyConstraint,
    String,
    Unicode,
    UniqueConstraint,
    text
)
from sqlalchemy.dialects.mssql import DATETIME2
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base
from company import Company
from role import Role


class User(Base):

    __tablename__ = "users"

    __table_args__ = (
        UniqueConstraint(
            "company_id",
            "email",
            name="uq_users_company_email"
        ),
        ForeignKeyConstraint(
            ["company_id", "role_id"],
            ["roles.company_id", "roles.id"],
            name="fk_users_company_role"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    company_id: Mapped[int] = mapped_column(
        ForeignKey("companies.id")
    )

    role_id: Mapped[int] = mapped_column()

    full_name: Mapped[str] = mapped_column(
        Unicode(150)
    )

    email: Mapped[str] = mapped_column(
        String(254)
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

    role: Mapped[Role] = relationship(
        viewonly=True
    )