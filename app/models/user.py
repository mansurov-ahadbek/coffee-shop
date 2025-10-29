import enum

from sqlalchemy import Column, Integer, String, Boolean, Enum

from app.models.base import TimeStampedBase


class UserRole(enum.Enum):
    ADMIN = "admin"
    USER = "user"


class CustomUser(TimeStampedBase):
    __tablename__ = "custom_user"

    full_name = Column(String(150), nullable=True)
    email = Column(String(100), nullable=False,unique=True)
    password = Column(String(100), nullable=False)
    role = Column(Enum(UserRole), default=UserRole.USER, nullable=False)
    is_active = Column(Boolean, default=False, nullable=False)
    is_staff = Column(Boolean, default=False, nullable=False)
    is_superuser = Column(Boolean, default=False, nullable=False)

