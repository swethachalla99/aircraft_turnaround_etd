# Aircraft Turnaround ETD Predictor

The **Aircraft Turnaround ETD Predictor** is a full-stack dashboard designed to monitor flight turnaround operations, aggregate delay metrics, and predict Estimated Time of Departure (ETD) and delay risks.

## Tech Stack
- **Frontend**: React + Vite + TypeScript (Styled with custom premium glassmorphism dark-mode CSS and Recharts for visualization).
- **Backend**: FastAPI + Python (Modularised into Agents and Skills layers).
- **Analytics**: Pandas.
- **Data Source**: raw CSV parsing (`data/turnaround_sample.csv`).
- **Tests**: Pytest for backend, Vitest for frontend.
- **Deployment**: Docker Compose.

---

## System Architecture

The application implements a multi-agent system layout:
1. **Orchestrator Agent**: Coordinates CSV loading, validation, analytics, and predictions.
2. **Analytics Agent**: Computes airport performance and tail number histories.
3. **Prediction Agent**: Predicts turnaround time and delay risk levels.

Supported by three specialized skills:
1. **CSV Data Skill**: Reads and validates columns & schema.
2. **Turnaround Analytics Skill**: Computes Pandas aggregations.
3. **ETD Prediction Skill**: Implements rule-based deterministic calculations.

---

## Getting Started

### Prerequisites
- Docker & Docker Compose installed.

### Run the Application
From the project root folder, execute:
```bash
docker compose up --build
```
Once initialized:
- **Frontend Dashboard**: Open [http://localhost:3000](http://localhost:3000) in your browser.
- **Backend REST API**: Open [http://localhost:8000](http://localhost:8000) (or view docs at [http://localhost:8000/docs](http://localhost:8000/docs)).
- **Health Check**: Visit [http://localhost:8000/api/health](http://localhost:8000/api/health).

---

## Running Tests

### 1. Backend Tests (Pytest)
Run the unit test suite inside the backend Docker container:
```bash
# In PowerShell:
docker run --rm -v "${PWD}/tests:/app/tests" aircraft-turnaround-etd-backend pytest tests/

# In Git Bash / Linux:
docker run --rm -v "$(pwd)/tests:/app/tests" aircraft-turnaround-etd-backend pytest tests/
```

### 2. Frontend Smoke Tests (Vitest)
Locally under `app/frontend/` or through docker:
```bash
cd app/frontend
npm run test
```