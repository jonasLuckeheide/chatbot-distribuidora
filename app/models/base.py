"""
Base declarativa para todos los modelos — SQLAlchemy 2.0.
Mismo patrón que kito-pos (models/base.py).
"""
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass
