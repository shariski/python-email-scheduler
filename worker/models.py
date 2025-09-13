from datetime import datetime
from sqlalchemy import Integer, String, func, DateTime, Enum
from sqlalchemy.orm import Mapped, mapped_column
from worker.db import db


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )


class Users(TimestampMixin, db.Model):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(200), unique=True, nullable=False)


class EmailQueue(TimestampMixin, db.Model):
    __tablename__ = "email_queue"

    id: Mapped[int] = mapped_column(primary_key=True)
    event_id: Mapped[int] = mapped_column(nullable=False)
    email_subject: Mapped[str] = mapped_column(String(255), nullable=False)
    email_content: Mapped[str] = mapped_column(String, nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    status: Mapped[str] = mapped_column(
        Enum("pending", "process", "success", name="status_enum"),
        nullable=False,
        server_default="pending"
    )
    retries: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    executions: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")

class Recipients(TimestampMixin, db.Model):
    __tablename__ = "recipients"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(nullable=False)

