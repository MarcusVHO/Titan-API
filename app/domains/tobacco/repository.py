from datetime import datetime, time, timedelta
from typing import List

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session
from sqlalchemy import select, func, case, desc, update

from app.domains.tobacco_weight.entities.boxes_weight_entity import BoxesWeightsModel
from .entity.orders_entity import OrdersModel
from .entity.tobacco_boxes_entity import TobaccoBoxesModel
from .entity.tobacco_report_entity import TobaccoReport
from app.domains.users.model import UsersModel


class TobaccoRepository:
    def __init__(self, session: Session):
        self.session = session
        self.orders = OrdersModel
        self.boxes = TobaccoBoxesModel
        self.boxes_weights = BoxesWeightsModel
        self.tobacco_report = TobaccoReport
        self.users = UsersModel

    def add_new_tobacco_order_in_db(self, order, user_id):
        try:
            order_instance = self.orders(
                order=int(order["order"]),
                type=order["type"],
                created_by=user_id
            )

            self.session.add(order_instance)
            self.session.flush()
            self.session.refresh(order_instance)

            db_instances = self._transform_items_in_db_instances(order["items"], order_instance.id)
            self.session.add_all(db_instances)
            self.session.commit()
            return True, order_instance

        except IntegrityError:
            self.session.rollback()
            return False, None

        except SQLAlchemyError:
            self.session.rollback()
            raise HTTPException(
                status_code=500,
                detail="Database error while saving order!"
            )

        except Exception:
            self.session.rollback()
            raise HTTPException(
                status_code=500,
                detail="Unexpected error while saving order!"
            )

    def get_order_in_db(self, order_number):
        try:
            old_order = self.session.query(self.orders).filter_by(order=order_number).first()
            if not old_order:
                raise HTTPException(
                    status_code=404,
                    detail="Item not found!"
                )
            return old_order

        except IntegrityError:
            self.session.rollback()
            return False, None

        except HTTPException:
            self.session.rollback()
            raise

        except SQLAlchemyError:
            self.session.rollback()
            raise HTTPException(
                status_code=500,
                detail="Database error while find order!"
            )

    def update_order_in_db(self, order_id, order, user_id):
        try:
            old_order = self.session.query(self.orders).filter_by(id=order_id).first()
            old_order.order = "555555"
            if not old_order:
                raise HTTPException(
                    status_code=404,
                    detail="Item not found!"
                )

            type = old_order.type

            order_instance = self.orders(
                order=int(order["order"]),
                type=type,
                created_by=user_id
            )

            self.session.add(order_instance)
            self.session.flush()
            self.session.refresh(order_instance)

            report_list = self.session.query(self.tobacco_report).filter(self.tobacco_report.order_id == order_id)
            for report in report_list:
                report.order_id = order_instance.id
            
            db_instances = self._transform_items_in_db_instances(order["items"], order_instance.id)
            for instance in db_instances:
                item = self.session.query(self.boxes).filter(self.boxes.material_code == instance.material_code, self.boxes.order_id == order_id).first()
                if not item:
                    continue
                instance.checked = item.checked
                instance.checked_at = item.checked_at
                instance.created_time = item.created_time
                instance.checked_by = item.checked_by
                self.session.delete(item)

            self.session.query(self.boxes).filter(self.boxes.order_id == order_id).delete()
            self.session.delete(old_order)
            self.session.add_all(db_instances)
            self.session.commit()
            return True, order_instance

        except IntegrityError:
            self.session.rollback()
            return False, None

        except HTTPException:
            self.session.rollback()
            raise

        except SQLAlchemyError:
            self.session.rollback()
            raise HTTPException(
                status_code=500,
                detail="Database error while saving order!"
            )

        except Exception:
            self.session.rollback()
            raise HTTPException(
                status_code=500,
                detail="Unexpected error while saving order!"
            )




    def get_all_boxes_weights(self, material_codes:list):
        try:
            stmt = select(self.boxes_weights).where(
                self.boxes_weights.material_code.in_(material_codes)
            )
            result = self.session.execute(stmt).scalars().all()

            boxes_weights = []
            for item in result:
                boxe_weight = {
                    "material_code": item.material_code,
                    "weight": item.weight
                }
                boxes_weights.append(boxe_weight)
            return boxes_weights

        except IntegrityError:
            raise HTTPException(status_code=500, detail="Error in get boxes weights!")

        except SQLAlchemyError:
            raise HTTPException(
                status_code=500,
                detail="Database error while get orders!"
        )


    def _transform_items_in_db_instances(self, items, order) -> List[TobaccoBoxesModel]:
        db_instances = []
        for item in items:
            db_instances.append(
                self.boxes(
                    material_code=item["material_code"],
                    weight=item["quantity"],
                    unit=item["unit"],
                    storage_location=item["storage_location"],
                    is_fines=item["is_fines"],
                    order_id=order
                )
            )
        return db_instances


    def get_orders_in_bd(self, order_number=None, order_type=None, order_create_date=None):
        try:
            stmt = (
                select(
                    self.orders.order.label("order"),
                    self.orders.status,
                    self.orders.type,
                    self.orders.created_time,
                    func.sum(
                        case((self.boxes.checked.is_(True), 1), else_=0)
                    ).label("qtd_materials_checked"),
                    func.count(self.boxes.id).label("qtd_materials"),
                    func.sum(
                        case((self.boxes.is_fines.is_(True), 1), else_=0)
                    ).label("qtd_fines"),
                    func.max(self.orders.id).label("last_order_id")
                )
                .join(self.boxes, self.boxes.order_id == self.orders.id)
                .group_by(self.orders.order, self.orders.status, self.orders.type)
                .order_by(desc(func.max(self.orders.id)))
                .limit(200)
            )

            if order_number:
                stmt = stmt.where(self.orders.order.like(f"{order_number}%"))

            if order_type:
                stmt = stmt.where(self.orders.type == order_type)

            if order_create_date:
                if isinstance(order_create_date, str):
                    order_create_date = datetime.strptime(order_create_date, "%Y-%m-%d").date()

                start = datetime.combine(order_create_date, time.min)
                end = datetime.combine(order_create_date, time.max)


                stmt = stmt.where(self.orders.created_time.between(start, end))

            result = self.session.execute(stmt).all()
            print(result)
            response = []
            for item in result:
                response.append({
                    "order": item.order,
                    "status": item.status,
                    "type": item.type,
                    "qtd_materials_checked": int(item.qtd_materials_checked),
                    "qtd_materials": item.qtd_materials,
                    "qtd_fines": int(item.qtd_fines),
                    "created_time": item.created_time
                })
            return response

        except SQLAlchemyError:
            raise HTTPException(
                status_code=500,
                detail="Database error while get orders!"
            )

    def get_order_data_in_db(self, order: int):
        try:
            stmt = select(self.orders).where(self.orders.order == order)
            result = self.session.scalar(stmt)

            if not result:
                raise HTTPException(status_code=404, detail="Item not found!")


            return {
                "id": result.id,
                "order": result.order,
                "status": result.status
            }

        except SQLAlchemyError:
            raise HTTPException(
                status_code=500,
                detail="Database error while get orders!"
            )
        except HTTPException:
            raise

        except Exception:
            raise HTTPException(
                status_code=500,
                detail="Unexpected error while get orders!"
            )



    def update_order_status(self, order_id:int, status:str):
        if status not in ["PENDING", "CANCELED", "COMPLETED"]:
            raise HTTPException(status_code=422, detail="Unrecognized status!")

        try:
            stmt = (
                update(self.orders)
                .where(self.orders.id == order_id)
                .values(status=status)
            )

            self.session.execute(stmt)
            self.session.commit()

        except SQLAlchemyError:
            raise HTTPException(
                status_code=500,
                detail="Database error while update status orders!"
            )

    def add_report_in_db(self, user_id:int, action:str, order_id:int, observation:str = None):
        try:
            new_register = self.tobacco_report(
                user_id = user_id,
                action = action,
                order_id = order_id,
                observation = observation
            )
            self.session.add(new_register)
            self.session.commit()


        except SQLAlchemyError:
            raise HTTPException(
                status_code=500,
                detail="Database error while update status orders!"
            )

    def get_report_materials(self, order_id):
        try:
            db_instances = (
                self.session.query(self.boxes, self.users)
                .outerjoin(self.users, self.boxes.checked_by == self.users.id)
                .filter(self.boxes.order_id == order_id)
                .all()
            )

            materials = []
            for box, user in db_instances:
                materials.append({
                    "id": box.id,
                    "material_code": box.material_code,
                    "checked_by": user.name if user else None,
                    "batch": box.batch,
                    "checked_at": box.checked_at
                })

            return materials

        except SQLAlchemyError:
            raise HTTPException(
                status_code=500,
                detail="Database error while getting material report!"
            )


    def get_report_registers(self, order_id):
        try:
            db_instances = (
                self.session.query(self.tobacco_report, self.users)
                .outerjoin(self.users, self.tobacco_report.user_id == self.users.id)
                .filter(self.tobacco_report.order_id == order_id)
                .all()
            )

            registers = []
            for report, user in db_instances:
                registers.append({
                    "id": report.id,
                    "action": report.action,
                    "user": user.name,
                    "observation": report.observation,
                    "created_time": report.created_time
                })

            return registers

        except SQLAlchemyError:
            raise HTTPException(
                status_code=500,
                detail="Database error while getting material report!"
            )



