from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict, Any
from models import FlightRecord, PredictionResult, AirportCongestionMetric, TailDelayMetric, HealthResponse
from agents.orchestrator import OrchestratorAgent

app = FastAPI(title="Aircraft Turnaround ETD Predictor API")

# Enable CORS for frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Instantiate the manager
orchestrator = OrchestratorAgent()

@app.get("/api/flights", response_model=List[FlightRecord])
def get_flights():
    """Retrieve all validated flight turnaround records."""
    flights = orchestrator.get_flights()
    if not flights and orchestrator.error_messages:
        raise HTTPException(status_code=500, detail=orchestrator.error_messages[0])
    return flights

@app.get("/api/predictions", response_model=List[PredictionResult])
def get_predictions():
    """Retrieve turnaround and ETD predictions for all flights."""
    predictions = orchestrator.get_predictions()
    if not predictions and orchestrator.error_messages:
        raise HTTPException(status_code=500, detail=orchestrator.error_messages[0])
    return predictions

@app.get("/api/analytics/airports", response_model=List[AirportCongestionMetric])
def get_airport_analytics():
    """Retrieve aggregated airport congestion and delay analytics."""
    return orchestrator.get_airport_analytics()

@app.get("/api/analytics/tails", response_model=List[TailDelayMetric])
def get_tail_analytics():
    """Retrieve aggregated tail history delay analytics."""
    return orchestrator.get_tail_analytics()

@app.get("/api/analytics/crew")
def get_crew_analytics():
    """Retrieve aggregated crew schedule risk analytics."""
    return orchestrator.get_crew_analytics()

@app.get("/api/health", response_model=HealthResponse)
def get_health():
    """Retrieve system health and CSV loading status."""
    status = orchestrator.get_health_status()
    return HealthResponse(
        status=status["status"],
        csv_loaded=status["csv_loaded"],
        total_records=status["total_records"]
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
