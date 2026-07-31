from sqlalchemy import Column, ForeignKey, Integer, String, DateTime
from app.database.database import db


Base = db.Base

class AuthModel(Base):
    __tablename__ = "auth"

    id = Column("id", Integer, primary_key=True)
    token = Column("token", String(255), nullable=True, unique=True)
    last_movement = Column("last_movement", DateTime)
    id_user = Column("id_user", ForeignKey("users.id"))


    def __init__(self, token, id_user, last_movement=None):
        self.token = token
        self.last_movement = last_movement
        self.id_user = id_user

