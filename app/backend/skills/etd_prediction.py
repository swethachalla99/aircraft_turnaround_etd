from typing import Dict, Any
from models import FlightRecord, PredictionResult

class ETDPredictionSkill:
    @staticmethod
    def time_to_minutes(time_str: str) -> int:
        """Converts HH:mm time string to minutes since midnight."""
        try:
            h, m = map(int, time_str.split(":"))
            return h * 60 + m
        except Exception:
            return 0

    @staticmethod
    def minutes_to_time(minutes: int) -> str:
        """Converts minutes since midnight back to HH:mm (wrapping past 24 hours if needed)."""
        minutes = minutes % (24 * 60)
        h = minutes // 60
        m = minutes % 60
        return f"{h:02d}:{m:02d}"

    def predict_flight(self, record: FlightRecord) -> PredictionResult:
        # 1. Base scheduled turnaround minutes
        scheduled_turnaround = record.scheduled_turnaround_minutes
        
        # 2. Late aircraft delay impact
        late_aircraft_impact = record.late_aircraft_delay_minutes * 0.35
        
        # 3. Congestion impact
        if record.airport_congestion_score > 75:
            congestion_impact = 15
        elif record.airport_congestion_score >= 50:
            congestion_impact = 7
        else:
            congestion_impact = 0
            
        # 4. Cleaning impact
        cleaning_impact = 10 if record.cleaning_required.lower() == "yes" else 0
        
        # 5. Catering impact
        catering_impact = 8 if record.catering_required.lower() == "yes" else 0
        
        # 6. Maintenance impact
        maintenance_impact = 25 if record.maintenance_required.lower() == "yes" else 0
        
        # 7. Crew impact
        # Difference between crew availability and actual arrival (if crew is late)
        actual_arrival_min = self.time_to_minutes(record.inbound_arrival_actual)
        crew_avail_min = self.time_to_minutes(record.crew_available_time)
        crew_late_min = max(0, crew_avail_min - actual_arrival_min)
        
        # Additional crew duty pressures
        duty_pressure = 12 if record.crew_duty_minutes_used > 480 else 0
        leg_pressure = 8 if record.crew_leg_count_today > 3 else 0
        
        crew_impact = crew_late_min + duty_pressure + leg_pressure
        
        # 8. Tail history impact
        if record.previous_tail_delay_rate > 0.4:
            tail_history_impact = 12
        elif record.previous_tail_delay_rate > 0.2:
            tail_history_impact = 6
        else:
            tail_history_impact = 0
            
        # Total Predicted Actual Turnaround Time (ATT)
        # We round to nearest integer
        predicted_ATT = int(round(
            scheduled_turnaround +
            late_aircraft_impact +
            congestion_impact +
            cleaning_impact +
            catering_impact +
            maintenance_impact +
            crew_impact +
            tail_history_impact
        ))
        
        # Predicted Departure Time (minutes since midnight) = actual arrival + predicted ATT
        predicted_departure_min = actual_arrival_min + predicted_ATT
        
        # Format predicted departure to HH:mm
        predicted_ETD = self.minutes_to_time(predicted_departure_min)
        
        # Calculate predicted departure delay (minutes)
        scheduled_departure_min = self.time_to_minutes(record.next_departure_scheduled)
        
        # If departure time is past scheduled departure, calculate delay
        # Handling potential midnight wrapping:
        # If scheduled departure is early morning (e.g. 00:30) and actual arrival was late evening (e.g. 23:45)
        diff_minutes = predicted_departure_min - scheduled_departure_min
        if diff_minutes < -1200: # Probably wrapped past midnight (e.g. scheduled next day)
            diff_minutes += 1440
        elif diff_minutes > 1200: # Scheduled late night, arrival early morning
            diff_minutes -= 1440
            
        departure_delay = max(0, diff_minutes)
        
        # Assign risk level based on delay minutes
        if departure_delay <= 5:
            risk_level = "LOW"
        elif departure_delay <= 20:
            risk_level = "MEDIUM"
        else:
            risk_level = "HIGH"
            
        return PredictionResult(
            flight_id=record.flight_id,
            tail_number=record.tail_number,
            origin_airport=record.origin_airport,
            destination_airport=record.destination_airport,
            inbound_arrival_actual=record.inbound_arrival_actual,
            next_departure_scheduled=record.next_departure_scheduled,
            predicted_ATT=predicted_ATT,
            predicted_ETD=predicted_ETD,
            departure_delay_minutes=departure_delay,
            risk_level=risk_level
        )
