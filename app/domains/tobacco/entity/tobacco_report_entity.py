from datetime import datetime

from sqlalchemy import Integer, Column, String, DateTime, ForeignKey, Boolean, func

from app.database.database import db

Base = db.Base



class TobaccoReport(Base):
    __tablename__ = "tobacco_report"
    id = Column("id", Integer, primary_key=True)
    user_id = Column("user_id", ForeignKey("users.id"), nullable=False)
    action = Column("action", String(100), nullable=False)
    observation = Column("observation", String(255), nullable=True)
    order_id = Column("order_id", ForeignKey("tobacco_orders.id"), nullable=False)
    created_time = Column("created_time", DateTime, server_default=func.now(), nullable=False)

    def __init__(self, user_id, action, order_id, observation):
        self.user_id = user_id
        self.action = action
        self.order_id = order_id
        self.observation = observation
