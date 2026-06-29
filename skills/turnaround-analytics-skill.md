---
name: turnaround_analytics_skill
description: Analyzes turnaround data, airport congestion, tail delays, and crew risk factors.
---

# Turnaround Analytics Skill

## Purpose

Analyze flight turnaround metrics using Pandas to detect operational bottlenecks at airports, identify problematic tail numbers, and flag overworked crews.

## Metrics to Compute

### 1. Airport Congestion Analytics
- Average Congestion Score = `mean(airport_congestion_score)` grouped by `origin_airport`.
- Average Delay Minutes = `mean(departure_delay_minutes)` grouped by `origin_airport`.
- Flight Count = `count(flight_id)` grouped by `origin_airport`.

### 2. Tail-Number History Analytics
- Average Historical Turnaround Time = `mean(previous_tail_avg_turnaround_minutes)` grouped by `tail_number`.
- Historical Delay Rate = `mean(previous_tail_delay_rate)` grouped by `tail_number`.

### 3. Crew Schedule Risk Analytics
- Crew Availability Delay = `max(0, crew_available_time_minutes - inbound_arrival_actual_minutes)`.
- High Risk Crew Count = Number of crews where `crew_duty_minutes_used > 480` or `crew_leg_count_today > 3`.