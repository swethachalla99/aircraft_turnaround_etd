import os
import re
import pandas as pd
from typing import List, Dict, Any, Tuple
from models import FlightRecord

REQUIRED_COLUMNS = [
    "flight_id", "flight_date", "tail_number", "airline", "origin_airport",
    "destination_airport", "inbound_arrival_scheduled", "inbound_arrival_actual",
    "next_departure_scheduled", "aircraft_type", "gate_id", "airport_congestion_score",
    "scheduled_turnaround_minutes", "passenger_count", "baggage_volume",
    "cleaning_required", "catering_required", "maintenance_required",
    "crew_available_time", "crew_leg_count_today", "crew_duty_minutes_used",
    "weather_delay_minutes", "late_aircraft_delay_minutes",
    "previous_tail_avg_turnaround_minutes", "previous_tail_delay_rate"
]

class CSVDataSkill:
    def __init__(self, file_path: str = None):
        if file_path is None:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            candidates = [
                os.path.join(current_dir, "..", "..", "..", "data", "turnaround_sample.csv"),
                os.path.join(current_dir, "..", "..", "data", "turnaround_sample.csv"),
                os.path.join(current_dir, "..", "data", "turnaround_sample.csv"),
                "data/turnaround_sample.csv",
                "/app/data/turnaround_sample.csv"
            ]
            for path in candidates:
                normalized = os.path.abspath(path)
                if os.path.exists(normalized):
                    self.file_path = normalized
                    break
            else:
                self.file_path = os.path.abspath(candidates[0])
        else:
            self.file_path = file_path

    def validate_row(self, row: Dict[str, Any], index: int) -> Tuple[bool, str]:
        # Validate flight_id must not be empty
        if not row.get("flight_id") or str(row["flight_id"]).strip() == "":
            return False, f"Row {index}: flight_id must not be empty"
        
        # Validate tail_number must not be empty
        if not row.get("tail_number") or str(row["tail_number"]).strip() == "":
            return False, f"Row {index}: tail_number must not be empty"

        # Validate airport_congestion_score must be between 0 and 100
        try:
            congestion_score = int(row["airport_congestion_score"])
            if not (0 <= congestion_score <= 100):
                return False, f"Row {index}: airport_congestion_score must be between 0 and 100, got {congestion_score}"
        except (ValueError, TypeError):
            return False, f"Row {index}: airport_congestion_score must be an integer, got {row.get('airport_congestion_score')}"

        # Validate scheduled_turnaround_minutes must be greater than 0
        try:
            turnaround = int(row["scheduled_turnaround_minutes"])
            if turnaround <= 0:
                return False, f"Row {index}: scheduled_turnaround_minutes must be greater than 0, got {turnaround}"
        except (ValueError, TypeError):
            return False, f"Row {index}: scheduled_turnaround_minutes must be an integer, got {row.get('scheduled_turnaround_minutes')}"

        # Validate previous_tail_delay_rate must be between 0 and 1
        try:
            delay_rate = float(row["previous_tail_delay_rate"])
            if not (0.0 <= delay_rate <= 1.0):
                return False, f"Row {index}: previous_tail_delay_rate must be between 0 and 1, got {delay_rate}"
        except (ValueError, TypeError):
            return False, f"Row {index}: previous_tail_delay_rate must be a float, got {row.get('previous_tail_delay_rate')}"

        # Validate time fields must use HH:mm format
        time_fields = ["inbound_arrival_scheduled", "inbound_arrival_actual", "next_departure_scheduled", "crew_available_time"]
        time_pattern = re.compile(r"^\d{2}:\d{2}$")
        for field in time_fields:
            val = str(row.get(field, "")).strip()
            if not time_pattern.match(val):
                return False, f"Row {index}: {field} must use HH:mm format, got '{val}'"
            
            # Check hours and minutes range
            try:
                h, m = map(int, val.split(":"))
                if not (0 <= h < 24 and 0 <= m < 60):
                    return False, f"Row {index}: {field} time '{val}' is out of 24h range"
            except ValueError:
                return False, f"Row {index}: {field} invalid time values in '{val}'"

        return True, ""

    def load_and_validate(self) -> Tuple[List[FlightRecord], List[str], List[str]]:
        """
        Loads the CSV and validates records.
        Returns:
            - List of valid FlightRecord models
            - List of skip messages for invalid rows
            - List of error messages if execution fails (e.g. file missing, columns missing)
        """
        if not os.path.exists(self.file_path):
            return [], [], [f"CSV file not found at: {self.file_path}"]

        try:
            df = pd.read_csv(self.file_path)
        except Exception as e:
            return [], [], [f"Failed to read CSV file: {str(e)}"]

        # Check for missing required columns
        df_cols = [c.strip() for c in df.columns]
        missing_cols = [col for col in REQUIRED_COLUMNS if col not in df_cols]
        if missing_cols:
            return [], [], [f"Missing required columns in CSV: {', '.join(missing_cols)}"]

        # Standardize column names (strip whitespace)
        df.columns = df_cols

        valid_records = []
        skip_messages = []

        for idx, row in df.iterrows():
            row_dict = row.to_dict()
            # Clean string fields and convert values to standard types if needed
            is_valid, err_msg = self.validate_row(row_dict, idx + 1)
            if not is_valid:
                skip_messages.append(err_msg)
                continue

            try:
                # Convert appropriate columns to right types
                record = FlightRecord(
                    flight_id=str(row_dict["flight_id"]),
                    flight_date=str(row_dict["flight_date"]),
                    tail_number=str(row_dict["tail_number"]),
                    airline=str(row_dict["airline"]),
                    origin_airport=str(row_dict["origin_airport"]),
                    destination_airport=str(row_dict["destination_airport"]),
                    inbound_arrival_scheduled=str(row_dict["inbound_arrival_scheduled"]),
                    inbound_arrival_actual=str(row_dict["inbound_arrival_actual"]),
                    next_departure_scheduled=str(row_dict["next_departure_scheduled"]),
                    aircraft_type=str(row_dict["aircraft_type"]),
                    gate_id=str(row_dict["gate_id"]),
                    airport_congestion_score=int(row_dict["airport_congestion_score"]),
                    scheduled_turnaround_minutes=int(row_dict["scheduled_turnaround_minutes"]),
                    passenger_count=int(row_dict["passenger_count"]),
                    baggage_volume=int(row_dict["baggage_volume"]),
                    cleaning_required=str(row_dict["cleaning_required"]),
                    catering_required=str(row_dict["catering_required"]),
                    maintenance_required=str(row_dict["maintenance_required"]),
                    crew_available_time=str(row_dict["crew_available_time"]),
                    crew_leg_count_today=int(row_dict["crew_leg_count_today"]),
                    crew_duty_minutes_used=int(row_dict["crew_duty_minutes_used"]),
                    weather_delay_minutes=int(row_dict["weather_delay_minutes"]),
                    late_aircraft_delay_minutes=int(row_dict["late_aircraft_delay_minutes"]),
                    previous_tail_avg_turnaround_minutes=int(row_dict["previous_tail_avg_turnaround_minutes"]),
                    previous_tail_delay_rate=float(row_dict["previous_tail_delay_rate"])
                )
                valid_records.append(record)
            except Exception as e:
                skip_messages.append(f"Row {idx + 1}: Unexpected schema conversion error: {str(e)}")

        return valid_records, skip_messages, []
