"""Модели сервиса payment"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


class Payment(Base):
    """Модель Payment"""
