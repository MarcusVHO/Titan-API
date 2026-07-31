from datetime import datetime, timezone

from sqlalchemy import Integer, Column, String, DateTime, ForeignKey, UniqueConstraint, func

from app.database.database import db

Base = db.Base

class OrdersModel(Base):
    __tablename__ = "tobacco_orders"
    id = Column("id", Integer, primary_key=True)
    order = Column("order", Integer, nullable=False)
    type = Column("type", String(10), nullable=False)
    status =  Column("status", String(10), nullable=False, default="PENDING")
    created_by = Column("created_by", ForeignKey("users.id"), nullable=False)
    created_time = Column("created_time", DateTime, server_default=func.now(), nullable=False)

    __table_args__ = (
        UniqueConstraint(
            "order",
            "type",
            name="uq_order_number_type"
        ),
    )

    def __init__(self, order, type, created_by, status = None):
        self.order = order
        self.type = type
        self.status = status
        self.created_by = created_by