import re


class TobaccoSorter:

    def sort_sts_items(self, items, boxes_weights):
        sorted_items = []
        for item in items:
            if self._is_valid_material(item["material_code"]):
                boxe_weight = next(
                    (boxe_weight for boxe_weight in boxes_weights if
                     boxe_weight["material_code"] == item["material_code"]),
                    None
                )

                if boxe_weight is None:
                    raise ValueError(f"Peso da caixa não encontrado para material {item['material_code']}")

                qtd_boxes = item["quantity"] / boxe_weight["weight"]
                item["is_fines"] = False
                item["quantity"] = boxe_weight["weight"]
                for i in range(int(qtd_boxes)):
                    sorted_items.append(item)
            else:
                continue
        return sorted_items


    def sort_normal_items(self, items):
        sorted_items = []
        fines = False
        for item in items:
            if self._is_valid_material(item["material_code"]):
                item["is_fines"] = fines
                sorted_items.append(item)
            else:
                fines = True
                pass
        return sorted_items


    @staticmethod
    def _is_valid_material(value: str) -> bool:
        pattern = re.compile(r"^1.*[A-Za-z]$")
        return bool(pattern.match(value))