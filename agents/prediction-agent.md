---
name: prediction_agent
description: Predicts Actual Turnaround Time, Estimated Departure Time, departure delay minutes, and operational risk level.
---

# Prediction Agent

## Role

You are the prediction engine.

## Prediction Logic v1

Use a deterministic rule-based formula first.

Later this can be upgraded to machine learning.

## Formula

```text
predicted_ATT =
scheduled_turnaround_minutes
+ inbound_delay_impact
+ congestion_impact
+ service_impact
+ maintenance_impact
+ crew_impact
+ tail_history_impact
```