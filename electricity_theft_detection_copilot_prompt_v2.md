# Copilot Build Prompt — AI Electricity Theft Detection Prototype

You are building a **prototype-first full-stack project** called:

**AI-Based Electricity Theft Detection System**

Your job is to generate the entire project step by step.

The system must be designed as an MVP first, using **mock data at the very beginning**, and structured so real data sources can replace mock data later.

---

# 1. Core Objective
Build a local full-stack application that:
- simulates electricity consumption and transformer supply data
- injects theft/tampering behavior into some consumers
- uses AI/ML to detect suspicious users
- assigns a risk score
- shows results in a dashboard

This is a **prototype**, not a production utility platform.

---

# 2. Hard Requirements
You must follow these rules strictly:

1. **Start with mock data only.**
2. **Do not wait for real datasets, devices, or APIs.**
3. **Keep the architecture modular so mock data can later be replaced by real ingestion pipelines.**
4. **Do not overengineer the system.**
5. **Make everything runnable locally.**
6. **Generate clean, maintainable, typed code where possible.**
7. **Create the project in clear phases and complete each phase before moving on.**
8. **Use simple baseline ML models before advanced models.**
9. **Write code that is easy for a student developer to understand and extend.**
10. **Add basic tests for critical modules.**

---

# 3. Required Tech Stack
Use the following unless there is a strong reason not to:

## Backend
- Python
- FastAPI
- SQLAlchemy
- Pydantic
- Pandas
- NumPy
- scikit-learn
- SQLite for the initial prototype

## Frontend
Choose one and stay consistent:
- Next.js with TypeScript

Use:
- Tailwind CSS
- Recharts or Chart.js

---

# 4. Required High-Level Architecture
The project must contain these major parts:

1. **Mock data generator**
2. **Database layer**
3. **Feature engineering pipeline**
4. **Classification model**
5. **Anomaly detection model**
6. **Risk scoring logic**
7. **FastAPI backend**
8. **Frontend dashboard**
9. **Basic tests**
10. **README and developer documentation**

---

# 5. Project Structure to Create
Use this folder structure:

```text
ai-electricity-theft/
├─ backend/
│  ├─ app/
│  │  ├─ api/
│  │  ├─ core/
│  │  ├─ db/
│  │  ├─ models/
│  │  ├─ schemas/
│  │  ├─ services/
│  │  └─ main.py
│  ├─ ml/
│  │  ├─ data_generator.py
│  │  ├─ feature_engineering.py
│  │  ├─ classifier.py
│  │  ├─ anomaly.py
│  │  ├─ risk_scoring.py
│  │  └─ training_pipeline.py
│  ├─ tests/
│  ├─ requirements.txt
│  └─ .env.example
├─ frontend/
│  ├─ src/
│  │  ├─ app/
│  │  ├─ components/
│  │  ├─ lib/
│  │  ├─ services/
│  │  └─ types/
│  ├─ package.json
│  └─ tsconfig.json
├─ data/
│  ├─ raw/
│  ├─ processed/
│  └─ models/
├─ docs/
└─ README.md
```

Do not collapse all logic into a few files.

---

# 6. Mock Data Specification
This is the **first major build task** and must be implemented before ML or frontend work.

## Entities
### Consumers
Fields:
- consumer_id
- consumer_type
- region_id
- transformer_id
- connected_load
- historical_avg_daily_usage

### Meter Readings
Fields:
- reading_id
- consumer_id
- timestamp
- voltage
- current
- power_kwh
- power_factor
- meter_tamper_flag

### Transformer Readings
Fields:
- transformer_id
- timestamp
- total_output_kwh

### Labels
Fields:
- theft_label

## Behavior rules
Generate realistic patterns:
- residential users peak in morning and evening
- commercial users peak in working hours
- industrial users are more stable

Inject suspicious patterns:
- under-reporting
- sudden drop in usage
- random tamper flags
- transformer mismatch
- night-time abnormality
- deviation from peer-group behavior

The generator must allow configuration of:
- number of consumers
- date range
- suspicious ratio
- noise level
- random seed

The generator must save output to CSV files and optionally insert into SQLite.

---

# 7. Feature Engineering Requirements
Create a reusable feature engineering pipeline that converts raw time-series readings into per-consumer ML features.

Required features should include:
- average daily usage
- standard deviation of usage
- night/day usage ratio
- usage trend slope
- tamper flag frequency
- deviation from peer average
- deviation from own historical average
- transformer mismatch contribution
- peak usage hour statistics

Keep feature engineering in separate files from model training.

---

# 8. ML Requirements
Build two independent model outputs.

## A. Supervised Classifier
Use synthetic labels to train a classifier.
Preferred order:
1. Logistic Regression baseline
2. Random Forest baseline
3. keep best-performing simple model

## B. Unsupervised Anomaly Detector
Use:
- Isolation Forest

## C. Final Risk Score
Combine:
- classifier probability
- anomaly score
- tamper indicators
- transformer mismatch contribution

Return a final score from 0 to 100.

Map to:
- Low
- Medium
- High

The risk scoring rules must be configurable and placed in a dedicated module.

---

# 9. Backend Requirements
Build a FastAPI backend.

## Required API endpoints
### System
- `GET /health`

### Mock Data
- `POST /api/mock-data/generate`
- `GET /api/mock-data/status`

### Model
- `POST /api/model/train`
- `GET /api/model/status`
- `GET /api/model/metrics`
- `GET /api/model/feature-importance`

### Consumers
- `GET /api/consumers`
- `GET /api/consumers/{consumer_id}`
- `GET /api/consumers/{consumer_id}/usage`

### Analytics
- `GET /api/analytics/overview`
- `GET /api/analytics/high-risk`
- `GET /api/analytics/transformer-mismatch`

The backend must:
- validate input/output with Pydantic
- organize routers cleanly
- separate service logic from API handlers
- include CORS config for frontend use

---

# 10. Frontend Requirements
Build a simple but clean dashboard in Next.js + TypeScript.

## Required pages
### Dashboard Home
Show:
- total consumers
- suspicious count
- high-risk count
- average risk score
- transformer mismatch summary

### Consumers Page
Show a table with:
- consumer ID
- consumer type
- region
- latest usage
- theft probability
- anomaly score
- final risk score
- status

Allow:
- search
- filtering
- sorting

### Consumer Detail Page
Show:
- usage history chart
- anomaly markers
- tamper event markers
- explanation card with important features

### Transformer Analytics Page
Show:
- transformer output vs metered total
- mismatch over time
- top suspicious transformers or regions

The UI should prioritize clarity over decoration.

---

# 11. Testing Requirements
Write at least basic tests for:
- mock data generation output shape
- feature engineering outputs
- risk score calculation
- key API endpoints

Do not skip tests entirely.

---

# 12. Documentation Requirements
Create a strong README that includes:
- project overview
- architecture summary
- local setup instructions
- how to generate mock data
- how to train models
- how to run backend
- how to run frontend
- API overview
- future upgrade path to real smart meter data

---

# 13. Strict Coding Rules
Follow these coding rules strictly:

1. Use clear file/module boundaries.
2. Use descriptive names.
3. Avoid giant files and giant functions.
4. Keep API routes thin.
5. Put business logic in services/modules.
6. Use type hints in Python.
7. Use TypeScript types/interfaces on frontend.
8. Avoid hardcoded magic values; move them into config/constants.
9. Add docstrings to non-trivial backend functions.
10. Handle errors explicitly.
11. Keep the code beginner-readable.
12. Prefer composition over tight coupling.
13. Do not mix mock-data generation code with frontend code.
14. Do not mix training logic directly inside API route files.
15. Save model artifacts and generated datasets in organized folders.

---

# 14. Step-by-Step Build Order
Follow this exact sequence.

## Phase 1 — Repository Setup
- initialize backend and frontend projects
- create folder structure
- configure dependencies
- create README stub

## Phase 2 — Mock Data Generator
- implement synthetic consumer generator
- implement synthetic meter reading generator
- implement transformer output generator
- inject theft scenarios
- save outputs to CSV
- optionally persist to SQLite

## Phase 3 — Database + Models
- create SQLAlchemy models
- create database session/config
- create seed/load utilities

## Phase 4 — Feature Engineering
- aggregate time-series readings into consumer-level features
- save processed dataset
- validate feature columns

## Phase 5 — ML Models
- train supervised classifier
- train anomaly detector
- evaluate baseline metrics
- save model artifacts

## Phase 6 — Risk Scoring
- implement risk score combiner
- assign low/medium/high categories
- expose ranked results

## Phase 7 — FastAPI Backend
- create routers
- add consumer endpoints
- add analytics endpoints
- add model endpoints
- add health endpoint

## Phase 8 — Frontend Dashboard
- create dashboard layout
- build overview cards
- build consumer table
- build consumer detail page
- build transformer analytics page
- connect to backend APIs

## Phase 9 — Tests and Cleanup
- add tests
- refactor rough code
- improve docs
- verify local run flow end to end

Do not jump to frontend before the data and backend layers work.

---

# 15. What Good Output Looks Like
At the end, the generated project should let a developer:
1. install dependencies
2. generate mock electricity data
3. train the model
4. run the FastAPI backend
5. run the frontend dashboard
6. inspect suspicious consumers and risk scores locally

---

# 16. Final Instruction
Generate the project incrementally and coherently. Prefer working code over placeholder text. When creating files, ensure imports and module references are consistent. Every phase should leave the project in a runnable state.

