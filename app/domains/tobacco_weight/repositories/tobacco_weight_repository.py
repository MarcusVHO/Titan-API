from datetime import datetime

from fastapi import HTTPException
from sqlalchemy import true, select, delete
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from ..entities.boxes_weight_entity import BoxesWeightsModel


class TobaccoWeightRepository:
    def __init__(self, session:Session):
        self.session = session
        self.boxes = BoxesWeightsModel

    def create_new_box_weight_in_db(self, material:str, weight:int, user_id:int):
        try:
            box = self.session.query(self.boxes).filter_by(material_code=material).first()

            if box is not None:
                raise HTTPException(status_code=400, detail="Box already exists!")

            box_weight_instance = self.boxes(
                material_code=material,
                weight=weight,
                created_by=user_id,
            )
            self.session.add(box_weight_instance)
            self.session.commit()

            self.session.refresh(box_weight_instance)
            print(box_weight_instance.created_time)

        except SQLAlchemyError as e:
            raise HTTPException(status_code=400, detail="Database error while creating new box weight!")



    def select_box_weight_by_material_code(self, material:str=None):
        try:
            stmt = (select(self.boxes).limit(100))

            if material:
                stmt = stmt.where(self.boxes.material_code == material)

            return self.session.execute(stmt).scalars().all()

        except SQLAlchemyError as e:
            raise HTTPException(status_code=400, detail="Database error while select box weight!")


    def delete_box_weight_by_material_code(self, material_id:int):
        try:
            instace = self.session.query(self.boxes).filter_by(id=material_id).first()
            self.session.delete(instace)
            self.session.commit()
            return True

        except SQLAlchemyError as e:
            raise HTTPException(status_code=400, detail="Database error while select box weight!")