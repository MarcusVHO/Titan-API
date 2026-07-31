from typing import List
from fastapi import UploadFile, HTTPException
from app.infra.pdf.order_pdf_extractor import OrderPdfExtractor
from app.domains.tobacco.repository import TobaccoRepository
from app.domains.tobacco.service.tobacco_sorter import TobaccoSorter


class TobaccoService:
    def __init__(self, repository:TobaccoRepository):
        self.repository = repository
        self.tobacco_sorter = TobaccoSorter()

    async def save_tobacco_order(self, archives:List[UploadFile], item_type:str, user):
        self._validate_type(item_type)

        orders = [await OrderPdfExtractor.process_tobacco_order(archive, item_type) for archive in archives]

        orders_report = []
        for order in orders:
            order["items"] = self._process_items(order, item_type)

            order_added_status, ordem_db = self.repository.add_new_tobacco_order_in_db(order, user.id)

            if order_added_status:
                self.repository.add_report_in_db(user.id, "Adicionou Ordem de Producao", ordem_db.id)

            orders_report.append({
                "order": order["order"],
                "added": order_added_status
            })
        return orders_report


    async def update_tobacco_order(self, order_number:int, archive:UploadFile, user):
        old_order = self.repository.get_order_in_db(order_number)
        order = await OrderPdfExtractor.process_tobacco_order(archive, old_order.id)

        if old_order.order != int(order["order"]):
            print(order)
            raise HTTPException(status_code=403, detail="Item not supported for this operation!")

        order["items"] = self._process_items(order, old_order.type)
        order_added_status, ordem_db =self.repository.update_order_in_db(old_order.id, order, user.id)

        if order_added_status:
            self.repository.add_report_in_db(user.id, "Atualizou Ordem de Producao", ordem_db.id)

        orders_report = {
            "order": order["order"],
            "added": order_added_status
        }
        return orders_report


    def _process_items(self, order, item_type):
        if item_type == "NORMAL":
            return self.tobacco_sorter.sort_normal_items(order["items"])
        elif item_type == "STS":
            material_codes = [item["material_code"] for item in order["items"]]
            boxes_weights = self.repository.get_all_boxes_weights(material_codes)
            return self.tobacco_sorter.sort_sts_items(order["items"], boxes_weights)
        return None


    @staticmethod
    def _validate_type(text:str):
        VALID_TYPES = {"STS", "NORMAL"}
        if text not in VALID_TYPES:
            raise HTTPException(status_code=404, detail="Item not identified!")


    async def list_orders(self, order_number=None, order_type=None, order_create_date=None):
        result = self.repository.get_orders_in_bd(order_number, order_type, order_create_date)
        return result


    def update_order_status(self, order, status, user, observation):
        order_data = self.repository.get_order_data_in_db(order)
        self.repository.update_order_status(order_data["id"], status)
        self.repository.add_report_in_db(user.id, f"Alterou status da ordem para {status}", order_data["id"], observation)


    def get_report_data(self, order):
        order_data = self.repository.get_order_data_in_db(order)
        order_data["items"] = self.repository.get_report_materials(order_data["id"])
        order_data["others_registers"] = self.repository.get_report_registers(order_data["id"])
        return order_data