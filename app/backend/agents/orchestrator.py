from typing import List, Dict, Any
from skills.csv_data import CSVDataSkill
from agents.analytics import AnalyticsAgent
from agents.prediction import PredictionAgent
from models import FlightRecord, PredictionResult, AirportCongestionMetric, TailDelayMetric

class OrchestratorAgent:
    def __init__(self):
        self.csv_skill = CSVDataSkill()
        self.prediction_agent = PredictionAgent()
        self.analytics_agent = AnalyticsAgent()
        
        self.records: List[FlightRecord] = []
        self.skip_messages: List[str] = []
        self.error_messages: List[str] = []
        self.predictions: List[PredictionResult] = []
        
        self.load_data()

    def load_data(self):
        self.records, self.skip_messages, self.error_messages = self.csv_skill.load_and_validate()
        if not self.error_messages and self.records:
            # Pre-calculate predictions using Prediction Agent
            self.predictions = self.prediction_agent.predict_flights(self.records)

    def get_flights(self) -> List[FlightRecord]:
        return self.records

    def get_predictions(self) -> List[PredictionResult]:
        return self.predictions

    def get_airport_analytics(self) -> List[AirportCongestionMetric]:
        return self.analytics_agent.run_airport_analytics(self.records, self.predictions)

    def get_tail_analytics(self) -> List[TailDelayMetric]:
        return self.analytics_agent.run_tail_analytics(self.records, self.predictions)

    def get_crew_analytics(self) -> Dict[str, Any]:
        return self.analytics_agent.run_crew_analytics(self.records)

    def get_health_status(self) -> Dict[str, Any]:
        return {
            "status": "healthy" if not self.error_messages else "unhealthy",
            "csv_loaded": len(self.records) > 0,
            "total_records": len(self.records),
            "skipped_records_count": len(self.skip_messages),
            "errors": self.error_messages
        }
