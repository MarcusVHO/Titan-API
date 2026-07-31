from datetime import datetime, timezone

from sqlalchemy import Integer, Column, String, DateTime, ForeignKey, UniqueConstraint, Boolean, func

from app.database.database import db

Base = db.Base

class TobaccoBoxesModel(Base):
    __tablename__ = "tobacco_boxes"
    id = Column("id", Integer, primary_key=True)
    material_code =  Column("material_code", String(25), nullable=False)
    weight = Column("weight", Integer, nullable=False)
    unit = Column("unit", String(20), nullable=False)
    storage_location = Column("storage_location", String(25), nullable=False)
    is_fines = Column("is_fines", Boolean, nullable=False, default=False)
    checked = Column("checked", Boolean, nullable=False, default=False)
    checked_at = Column("checked_at", DateTime)
    checked_by = Column("checked_by", ForeignKey("users.id"))
    order_id = Column("order_id", Integer, ForeignKey("tobacco_orders.id"), nullable=False)
    batch = Column("batch", String(25), nullable=True)
    created_time = Column("created_time", DateTime, server_default=func.now(), nullable=False)

    def __init__(self, material_code, weight, unit, storage_location, is_fines, order_id, checked_at=None, checked_by=None, checked=None):
        self.material_code = material_code
        self.weight = weight
        self.unit = unit
        self.storage_location = storage_location
        self.is_fines = is_fines
        self.checked = checked
        self.checked_at = checked_at
        self.checked_by = checked_by
        self.order_id = order_id