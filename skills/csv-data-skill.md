---
name: csv_data_skill
description: Reads, validates, and prepares aircraft turnaround CSV data for analytics and prediction agents.
---

# CSV Data Skill

## Purpose

Read airline turnaround data from a CSV file.

## Required Columns

- flight_id
- flight_date
- tail_number
- airline
- origin_airport
- destination_airport
- inbound_arrival_scheduled
- inbound_arrival_actual
- next_departure_scheduled
- aircraft_type
- gate_id
- airport_congestion_score
- scheduled_turnaround_minutes
- passenger_count
- baggage_volume
- cleaning_required
- catering_required
- maintenance_required
- crew_available_time
- crew_leg_count_today
- crew_duty_minutes_used
- weather_delay_minutes
- late_aircraft_delay_minutes
- previous_tail_avg_turnaround_minutes
- previous_tail_delay_rate

## Validation Rules

- flight_id must not be empty
- tail_number must not be empty
- airport_congestion_score must be between 0 and 100
- scheduled_turnaround_minutes must be greater than 0
- previous_tail_delay_rate must be between 0 and 1
- time fields must use HH:mm format

## Error Handling

If columns are missing:

1. Report missing fields.
2. Stop prediction.
3. Show clear error message.

If one row is invalid:

1. Skip invalid row.
2. Continue processing valid rows.
3. Report skipped rows.