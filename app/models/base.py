from app.core.database import Base

from sqlalchemy import Column, Integer, ForeignKey, DateTime
from sqlalchemy.sql import func


class TimeStampedBase(Base):
    __abstract__ = True

    id = Column(Integer(), primary_key=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    created_by = Column(Integer, ForeignKey("custom_user.id"), nullable=True)
    updated_by = Column(Integer, ForeignKey("custom_user.id"), nullable=True)

