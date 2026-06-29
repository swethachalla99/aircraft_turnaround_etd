import os
import sys

# Add app/backend to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app", "backend"))

from main import app
from models import FlightRecord, PredictionResult
from skills.etd_prediction import ETDPredictionSkill
from skills.csv_data import CSVDataSkill
from skills.turnaround_analytics import TurnaroundAnalyticsSkill

def get_sample_record():
    return FlightRecord(
        flight_id="F1001",
        flight_date="2026-06-25",
        tail_number="N101AA",
        airline="AA",
        origin_airport="ORD",
        destination_airport="DFW",
        inbound_arrival_scheduled="08:00",
        inbound_arrival_actual="08:25",
        next_departure_scheduled="09:05",
        aircraft_type="A320",
        gate_id="G12",
        airport_congestion_score=78,
        scheduled_turnaround_minutes=65,
        passenger_count=156,
        baggage_volume=210,
        cleaning_required="yes",
        catering_required="yes",
        maintenance_required="no",
        crew_available_time="08:50",
        crew_leg_count_today=2,
        crew_duty_minutes_used=310,
        weather_delay_minutes=5,
        late_aircraft_delay_minutes=25,
        previous_tail_avg_turnaround_minutes=58,
        previous_tail_delay_rate=0.32
    )

def test_time_conversions():
    print("Testing time conversions...")
    skill = ETDPredictionSkill()
    assert skill.time_to_minutes("08:00") == 480
    assert skill.time_to_minutes("23:59") == 1439
    assert skill.time_to_minutes("00:00") == 0
    assert skill.minutes_to_time(480) == "08:00"
    assert skill.minutes_to_time(1439) == "23:59"
    assert skill.minutes_to_time(0) == "00:00"
    assert skill.minutes_to_time(1445) == "00:05"
    print("Time conversions passed.")

def test_etd_prediction():
    print("Testing ETD prediction...")
    skill = ETDPredictionSkill()
    rec = get_sample_record()
    pred = skill.predict_flight(rec)
    
    assert pred.flight_id == "F1001"
    assert pred.tail_number == "N101AA"
    assert pred.predicted_ATT == 138
    assert pred.predicted_ETD == "10:43"
    assert pred.departure_delay_minutes == 98
    assert pred.risk_level == "HIGH"
    print("ETD prediction passed.")

def test_csv_validation():
    print("Testing CSV validation...")
    skill = CSVDataSkill()
    valid_row = {
        "flight_id": "F123",
        "flight_date": "2026-06-25",
        "tail_number": "N999",
        "airline": "UA",
        "origin_airport": "ORD",
        "destination_airport": "LAX",
        "inbound_arrival_scheduled": "12:00",
        "inbound_arrival_actual": "12:15",
        "next_departure_scheduled": "13:00",
        "aircraft_type": "B737",
        "gate_id": "C10",
        "airport_congestion_score": "45",
        "scheduled_turnaround_minutes": "45",
        "passenger_count": "100",
        "baggage_volume": "100",
        "cleaning_required": "no",
        "catering_required": "no",
        "maintenance_required": "no",
        "crew_available_time": "12:30",
        "crew_leg_count_today": "2",
        "crew_duty_minutes_used": "200",
        "weather_delay_minutes": "0",
        "late_aircraft_delay_minutes": "0",
        "previous_tail_avg_turnaround_minutes": "50",
        "previous_tail_delay_rate": "0.15"
    }
    
    ok, err = skill.validate_row(valid_row, 1)
    assert ok, f"Should be valid: {err}"
    
    invalid_row = valid_row.copy()
    invalid_row["flight_id"] = ""
    ok, err = skill.validate_row(invalid_row, 1)
    assert not ok
    assert "flight_id must not be empty" in err
    print("CSV validation passed.")

if __name__ == "__main__":
    print("Starting manual test runner...")
    test_time_conversions()
    test_etd_prediction()
    test_csv_validation()
    print("All manual tests passed successfully!")
