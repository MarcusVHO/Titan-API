import re

from fastapi import HTTPException
from sqlalchemy import true

from .repository import TobaccoConferenceRepository
from app.domains.tobacco.repository import TobaccoRepository

class TobaccoConferenceService:
    def __init__(self, repository:TobaccoConferenceRepository, orders_repository:TobaccoRepository):
        self.repository = repository
        self.orders_repository = orders_repository

    def get_data_for_conference(self, order:int, user):
        order = self._get_complete_order(order)
        return order

    @staticmethod
    def check_if_order_is_completed(items):
        qtd_items_checked = 0
        for item in items:
            if not item["checked"]:
                qtd_items_checked += 1

        if qtd_items_checked == 0:
            return True
        return False

    def _get_complete_order(self, order:int):
        order = self.orders_repository.get_order_data_in_db(order)
        order["items"] = self.repository.get_material_data_in_db(order["id"])
        return order


    def check_item(self, order, checked_text, user):
        order = self._get_complete_order(order)

        normal_items = []
        fines = []
        for item in order["items"]:
            if item["is_fines"]:
                fines.append(item)
            else:
                normal_items.append(item)

        itens_not_checked = []
        for item in normal_items:
            if not item["checked"]:
                itens_not_checked.append(item)

        itens_not_checked_fines = []
        for item in fines:
            if not item["checked"]:
                itens_not_checked_fines.append(item)

        print(fines)
        print(itens_not_checked)
        print(itens_not_checked_fines)
        respost = ""
        if len(itens_not_checked) > 0:
            if itens_not_checked[0]["material_code"] in checked_text:
                self._check_material(checked_text, user, itens_not_checked[0], order)
                itens_not_checked.remove(itens_not_checked[0])

        if len(itens_not_checked_fines) > 0:
            if itens_not_checked_fines[0]["material_code"] in checked_text :
                self._check_material(checked_text, user, itens_not_checked_fines[0], order)
                itens_not_checked_fines.remove(itens_not_checked_fines[0])


        if len(itens_not_checked_fines) == 0 and len(itens_not_checked) == 0:
            self.orders_repository.add_report_in_db(user.id, "Completou conferencia", order["id"])
            self.orders_repository.update_order_status(order["id"], "COMPLETED")
            order["status"] = "COMPLETED"



        respost = self.get_data_for_conference(order["order"], user)
        if respost:
            return respost

        raise HTTPException(status_code=422, detail="item is incorrect!")

    def _check_material(self, checked_text, user, item, order):
        checked_text = checked_text.replace(item["material_code"], "", 1)
        batch = re.search(r"10(.*)", checked_text).group(1)
        if batch == "":
            raise HTTPException(status_code=422, detail="item is incorrect!")

        if self.repository.verify_batch(order["id"], item["material_code"], batch):
            raise HTTPException(status_code=422, detail="item is checked!")

        self.repository.update_box_check(item["id"], user.id, batch)
