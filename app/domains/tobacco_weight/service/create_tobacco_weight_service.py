from app.domains.tobacco_weight.repositories.tobacco_weight_repository import TobaccoWeightRepository


class CreateTobaccoWeightService:
    def __init__(self, repository:TobaccoWeightRepository):
        self.repository = repository

    def create(self, material:str, weight:int, user):
        self.repository.create_new_box_weight_in_db(material, weight, user.id)
        return