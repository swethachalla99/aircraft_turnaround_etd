from typing import List, Dict, Any
from skills.turnaround_analytics import TurnaroundAnalyticsSkill
from models import FlightRecord, PredictionResult, AirportCongestionMetric, TailDelayMetric

class AnalyticsAgent:
    def __init__(self):
        self.analytics_skill = TurnaroundAnalyticsSkill()

    def run_airport_analytics(
        self, records: List[FlightRecord], predictions: List[PredictionResult]
    ) -> List[AirportCongestionMetric]:
        return self.analytics_skill.analyze_airports(records, predictions)

    def run_tail_analytics(
        self, records: List[FlightRecord], predictions: List[PredictionResult]
    ) -> List[TailDelayMetric]:
        return self.analytics_skill.analyze_tails(records, predictions)

    def run_crew_analytics(self, records: List[FlightRecord]) -> Dict[str, Any]:
        return self.analytics_skill.analyze_crew_risk(records)
