from sqlalchemy import Boolean, Column, DateTime, Integer, String, func
from datetime import datetime, timezone
from app.database import db

Base = db.Base

class UsersModel(Base):
    __tablename__ = "users"

    id = Column("id", Integer, primary_key=True)
    oneid = Column("oneid", Integer, nullable=False, unique=True)
    name = Column("name", String(255), nullable=False)
    password = Column("password", String(255), nullable=False)
    role = Column("role", String(10), nullable=False)
    active = Column("active", Boolean, nullable=False)
    created_time = Column("created_time", DateTime,server_default=func.now(), nullable=False)

    def __init__(self, oneid, name, role, password, active=True):
        self.oneid = oneid
        self.name = name
        self.password = password
        self.role = role
        self.active = active
