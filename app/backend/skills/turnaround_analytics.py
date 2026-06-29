import pandas as pd
from typing import List, Dict, Any
from models import FlightRecord, PredictionResult, AirportCongestionMetric, TailDelayMetric

class TurnaroundAnalyticsSkill:
    @staticmethod
    def analyze_airports(
        records: List[FlightRecord], 
        predictions: List[PredictionResult]
    ) -> List[AirportCongestionMetric]:
        """
        Groups data by origin airport and calculates:
        - average congestion score
        - average predicted delay minutes
        - flight count
        """
        if not records:
            return []
            
        # Combine records and predictions by flight_id
        pred_map = {p.flight_id: p.departure_delay_minutes for p in predictions}
        
        data = []
        for r in records:
            data.append({
                "origin_airport": r.origin_airport,
                "airport_congestion_score": r.airport_congestion_score,
                "predicted_delay": pred_map.get(r.flight_id, 0)
            })
            
        df = pd.DataFrame(data)
        
        # Aggregate
        agg = df.groupby("origin_airport").agg(
            average_congestion_score=("airport_congestion_score", "mean"),
            average_delay_minutes=("predicted_delay", "mean"),
            flight_count=("predicted_delay", "count")
        ).reset_index()
        
        # Round values for display
        agg["average_congestion_score"] = agg["average_congestion_score"].round(1)
        agg["average_delay_minutes"] = agg["average_delay_minutes"].round(1)
        
        metrics = []
        for _, row in agg.iterrows():
            metrics.append(AirportCongestionMetric(
                origin_airport=str(row["origin_airport"]),
                average_congestion_score=float(row["average_congestion_score"]),
                average_delay_minutes=float(row["average_delay_minutes"]),
                flight_count=int(row["flight_count"])
            ))
            
        return metrics

    @staticmethod
    def analyze_tails(
        records: List[FlightRecord],
        predictions: List[PredictionResult]
    ) -> List[TailDelayMetric]:
        """
        Groups data by tail number and calculates:
        - average previous tail avg turnaround minutes
        - previous tail delay rate
        - predicted delay minutes average
        - flight count
        """
        if not records:
            return []
            
        pred_map = {p.flight_id: p.departure_delay_minutes for p in predictions}
        
        data = []
        for r in records:
            data.append({
                "tail_number": r.tail_number,
                "previous_tail_avg_turnaround_minutes": r.previous_tail_avg_turnaround_minutes,
                "previous_tail_delay_rate": r.previous_tail_delay_rate,
                "predicted_delay": pred_map.get(r.flight_id, 0)
            })
            
        df = pd.DataFrame(data)
        
        # Aggregate
        agg = df.groupby("tail_number").agg(
            previous_tail_avg_turnaround_minutes=("previous_tail_avg_turnaround_minutes", "mean"),
            previous_tail_delay_rate=("previous_tail_delay_rate", "mean"),
            predicted_delay_minutes_avg=("predicted_delay", "mean"),
            flight_count=("predicted_delay", "count")
        ).reset_index()
        
        agg["previous_tail_avg_turnaround_minutes"] = agg["previous_tail_avg_turnaround_minutes"].round(1)
        agg["previous_tail_delay_rate"] = agg["previous_tail_delay_rate"].round(3)
        agg["predicted_delay_minutes_avg"] = agg["predicted_delay_minutes_avg"].round(1)
        
        metrics = []
        for _, row in agg.iterrows():
            metrics.append(TailDelayMetric(
                tail_number=str(row["tail_number"]),
                previous_tail_avg_turnaround_minutes=float(row["previous_tail_avg_turnaround_minutes"]),
                previous_tail_delay_rate=float(row["previous_tail_delay_rate"]),
                predicted_delay_minutes_avg=float(row["predicted_delay_minutes_avg"]),
                flight_count=int(row["flight_count"])
            ))
            
        return metrics

    @staticmethod
    def analyze_crew_risk(records: List[FlightRecord]) -> Dict[str, Any]:
        """
        Performs analytics on crew schedule risks, including:
        - High duty minutes (>480)
        - High leg count today (>3)
        - Average crew duty minutes vs flight count
        """
        if not records:
            return {"high_risk_count": 0, "total_crews": 0, "details": []}
            
        df = pd.DataFrame([r.model_dump() for r in records])
        
        df["crew_is_high_duty"] = df["crew_duty_minutes_used"] > 480
        df["crew_is_high_legs"] = df["crew_leg_count_today"] > 3
        df["crew_high_risk"] = df["crew_is_high_duty"] | df["crew_is_high_legs"]
        
        high_risk_count = int(df["crew_high_risk"].sum())
        total_crews = len(df)
        
        # Group crew risk by airline
        airline_risk = df.groupby("airline").agg(
            total_flights=("flight_id", "count"),
            high_risk_flights=("crew_high_risk", "sum"),
            avg_duty_minutes=("crew_duty_minutes_used", "mean")
        ).reset_index()
        
        airline_risk["avg_duty_minutes"] = airline_risk["avg_duty_minutes"].round(1)
        
        return {
            "high_risk_count": high_risk_count,
            "total_crews": total_crews,
            "airline_risk": airline_risk.to_dict(orient="records")
        }
