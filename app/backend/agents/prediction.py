from typing import List
from skills.etd_prediction import ETDPredictionSkill
from models import FlightRecord, PredictionResult

class PredictionAgent:
    def __init__(self):
        self.prediction_skill = ETDPredictionSkill()

    def predict_flight(self, record: FlightRecord) -> PredictionResult:
        return self.prediction_skill.predict_flight(record)

    def predict_flights(self, records: List[FlightRecord]) -> List[PredictionResult]:
        return [self.predict_flight(record) for record in records]
