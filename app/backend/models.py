from pydantic import BaseModel
from typing import List, Optional

class FlightRecord(BaseModel):
    flight_id: str
    flight_date: str
    tail_number: str
    airline: str
    origin_airport: str
    destination_airport: str
    inbound_arrival_scheduled: str
    inbound_arrival_actual: str
    next_departure_scheduled: str
    aircraft_type: str
    gate_id: str
    airport_congestion_score: int
    scheduled_turnaround_minutes: int
    passenger_count: int
    baggage_volume: int
    cleaning_required: str
    catering_required: str
    maintenance_required: str
    crew_available_time: str
    crew_leg_count_today: int
    crew_duty_minutes_used: int
    weather_delay_minutes: int
    late_aircraft_delay_minutes: int
    previous_tail_avg_turnaround_minutes: int
    previous_tail_delay_rate: float

class PredictionResult(BaseModel):
    flight_id: str
    tail_number: str
    origin_airport: str
    destination_airport: str
    inbound_arrival_actual: str
    next_departure_scheduled: str
    predicted_ATT: int
    predicted_ETD: str
    departure_delay_minutes: int
    risk_level: str  # LOW, MEDIUM, HIGH

class AirportCongestionMetric(BaseModel):
    origin_airport: str
    average_congestion_score: float
    average_delay_minutes: float
    flight_count: int

class TailDelayMetric(BaseModel):
    tail_number: str
    previous_tail_avg_turnaround_minutes: float
    previous_tail_delay_rate: float
    predicted_delay_minutes_avg: float
    flight_count: int

class HealthResponse(BaseModel):
    status: str
    csv_loaded: bool
    total_records: int
