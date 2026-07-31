from app.domains.tobacco_weight.repositories.tobacco_weight_repository import TobaccoWeightRepository


class DeleteTobaccoWeightService:
    def __init__(self, repository:TobaccoWeightRepository):
        self.repository = repository

    def delete(self, material_id: int):
        self.repository.delete_box_weight_by_material_code(material_id)
        return