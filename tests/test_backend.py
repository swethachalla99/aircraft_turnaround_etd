import os
import sys
import pytest
from fastapi.testclient import TestClient

# Add both host development path and container runtime path to python path
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(base_dir, "app", "backend"))
sys.path.insert(0, base_dir)

from main import app
from models import FlightRecord, PredictionResult
from skills.etd_prediction import ETDPredictionSkill
from skills.csv_data import CSVDataSkill
from skills.turnaround_analytics import TurnaroundAnalyticsSkill

client = TestClient(app)

@pytest.fixture
def sample_flight_record():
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
    skill = ETDPredictionSkill()
    assert skill.time_to_minutes("08:00") == 480
    assert skill.time_to_minutes("23:59") == 1439
    assert skill.time_to_minutes("00:00") == 0
    assert skill.minutes_to_time(480) == "08:00"
    assert skill.minutes_to_time(1439) == "23:59"
    assert skill.minutes_to_time(0) == "00:00"
    # Wrapping test
    assert skill.minutes_to_time(1445) == "00:05"

def test_etd_prediction(sample_flight_record):
    skill = ETDPredictionSkill()
    pred = skill.predict_flight(sample_flight_record)
    
    assert pred.flight_id == "F1001"
    assert pred.tail_number == "N101AA"
    
    # Calculate manual values:
    # scheduled_turnaround = 65
    # late_aircraft_delay = 25 * 0.35 = 8.75
    # congestion_impact = 15 (since score 78 > 75)
    # cleaning = 10 (cleaning required is yes)
    # catering = 8 (catering required is yes)
    # maintenance = 0 (no)
    # crew_impact:
    #   actual_arrival_min = 8 * 60 + 25 = 505
    #   crew_avail_min = 8 * 60 + 50 = 530
    #   crew_late_min = 25
    #   duty_pressure = 0 (310 <= 480)
    #   leg_pressure = 0 (2 <= 3)
    #   crew_impact = 25
    # tail_history_impact = 6 (since previous_tail_delay_rate 0.32 is between 0.2 and 0.4)
    # Total predicted ATT = 65 + 8.75 + 15 + 10 + 8 + 0 + 25 + 6 = 137.75 -> round to 138
    assert pred.predicted_ATT == 138
    
    # predicted_departure = 505 + 138 = 643 mins (10:43)
    assert pred.predicted_ETD == "10:43"
    
    # scheduled departure = 9 * 60 + 5 = 545
    # delay = 643 - 545 = 98
    assert pred.departure_delay_minutes == 98
    assert pred.risk_level == "HIGH"

def test_csv_validation():
    skill = CSVDataSkill()
    # Test valid row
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
    
    # Test invalid row (empty flight_id)
    invalid_row = valid_row.copy()
    invalid_row["flight_id"] = ""
    ok, err = skill.validate_row(invalid_row, 1)
    assert not ok
    assert "flight_id must not be empty" in err

    # Test invalid congestion score
    invalid_row = valid_row.copy()
    invalid_row["airport_congestion_score"] = "150"
    ok, err = skill.validate_row(invalid_row, 1)
    assert not ok
    assert "congestion_score" in err

def test_api_endpoints():
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["csv_loaded"] is True
    
    response = client.get("/api/flights")
    assert response.status_code == 200
    assert len(response.json()) > 0
    
    response = client.get("/api/predictions")
    assert response.status_code == 200
    preds = response.json()
    assert len(preds) > 0
    assert "predicted_ATT" in preds[0]
    
    response = client.get("/api/analytics/airports")
    assert response.status_code == 200
    assert len(response.json()) > 0
    
    response = client.get("/api/analytics/tails")
    assert response.status_code == 200
    assert len(response.json()) > 0
    
    response = client.get("/api/analytics/crew")
    assert response.status_code == 200
    assert "high_risk_count" in response.json()
