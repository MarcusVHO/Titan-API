from datetime import datetime
from fastapi import HTTPException
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from sqlalchemy import select, update, exists

from app.domains.tobacco.entity.orders_entity import OrdersModel
from app.domains.tobacco.entity.tobacco_boxes_entity import TobaccoBoxesModel


class TobaccoConferenceRepository:
    def __init__(self, session:Session):
        self.session = session
        self.orders = OrdersModel
        self.boxes = TobaccoBoxesModel



    def get_material_data_in_db(self, order:int):
        try:
            stmt = select(self.boxes).where(self.boxes.order_id == order)
            result = self.session.scalars(stmt).all()

            items = []
            for item in result:
                items.append({
                    "id":item.id,
                    "material_code": item.material_code,
                    "checked": item.checked,
                    "is_fines":item.is_fines
                })
            return items

        except SQLAlchemyError:
            raise HTTPException(
                status_code=500,
                detail="Database error while get orders!"
            )

        except Exception:
            raise HTTPException(
                status_code=500,
                detail="Unexpected error while get orders!"
            )


    def update_box_check(self, box_id, user_id, batch):
        try:
            stmt = (
                update(self.boxes)
                .where(self.boxes.id == box_id)
                .values(
                    checked=True,
                    checked_by=user_id,
                    batch=batch,
                    checked_at=datetime.now()
                )
            )
            self.session.execute(stmt)
            self.session.commit()

        except SQLAlchemyError:
            raise HTTPException(
                status_code=500,
                detail="Database error while update box!"
            )

        except Exception:
            raise HTTPException(
                status_code=500,
                detail="Unexpected error while update box!"
            )

    def verify_batch (self, order_id, box_code, batch):
        try:
            stmt = select(
                exists().where(
                    self.boxes.order_id == order_id,
                    self.boxes.material_code == box_code,
                    self.boxes.batch == batch
                )
            )

            result =  self.session.execute(stmt).scalar()

            print(result)
            return result


        except SQLAlchemyError:
            raise HTTPException(
                status_code=500,
                detail="Database error while update box!"
            )