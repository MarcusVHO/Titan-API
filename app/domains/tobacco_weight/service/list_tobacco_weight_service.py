from app.domains.tobacco_weight.repositories.tobacco_weight_repository import TobaccoWeightRepository


class ListTobaccoWeightService:
    def __init__(self, repository:TobaccoWeightRepository):
        self.repository = repository

    def list(self, material:str = None):
        boxes_instances = self.repository.select_box_weight_by_material_code(material)
        boxes_weights_list = []
        for box in boxes_instances:
            boxes_weights_list.append(
                {
                    "id":box.id,
                    "material":box.material_code,
                    "weight":box.weight,
                    "created_by":box.created_by,
                    "created_at":box.created_time,
                }
            )
        return boxes_weights_list