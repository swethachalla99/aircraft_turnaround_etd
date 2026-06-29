---
name: etd_prediction_skill
description: Predicts Actual Turnaround Time, ETD, departure delay, and risk level for each aircraft turnaround.
---

# ETD Prediction Skill

## Purpose

Predict whether the next flight will depart late.

## Inputs

Use one flight turnaround row.

## Prediction Formula

```text
predicted_ATT =
scheduled_turnaround_minutes
+ late_aircraft_delay_minutes * 0.35
+ congestion_impact
+ cleaning_impact
+ catering_impact
+ maintenance_impact
+ crew_impact
+ tail_history_impact