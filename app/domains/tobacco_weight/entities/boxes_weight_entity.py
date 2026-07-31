from datetime import datetime, timezone

from sqlalchemy import Integer, Column, String, DateTime, ForeignKey, UniqueConstraint, func

from app.database.database import db

Base = db.Base
class BoxesWeightsModel(Base):
    __tablename__ = "boxes_weights"
    id = Column("id", Integer, primary_key=True)
    material_code = Column("material_code", String(25), nullable=False)
    weight = Column("weight", Integer, nullable=False)
    created_by = Column("created_by", ForeignKey("users.id"), nullable=False)
    created_time = Column("created_time", DateTime, server_default=func.now(), nullable=False)

    def __init__(self, material_code, weight, created_by):
        self.material_code = material_code
        self.weight = weight
        self.created_by = created_by