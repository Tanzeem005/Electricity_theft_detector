# Quick Start Guide

Get the electricity theft detection system running locally in 5 minutes.

## Prerequisites
- Python 3.9+
- Node.js 18+
- Git

## Installation

### 1. Backend Setup (Terminal 1)
```bash
cd backend
python -m venv venv

# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Frontend Setup (Terminal 2)
```bash
cd frontend
npm install
```

## Running the System

### Start Backend
```bash
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
python -m uvicorn app.main:app --reload
```
✓ Backend running at http://localhost:8000

### Start Frontend
```bash
cd frontend
npm run dev
```
✓ Frontend running at http://localhost:3000

## Generate and Analyze Data

### 1. Generate Mock Data
Navigate to API docs: http://localhost:8000/docs

Click **"Try it out"** on `/api/mock-data/generate`:
```json
{
  "num_consumers": 500,
  "num_transformers": 10,
  "days_of_data": 90,
  "theft_ratio": 0.15,
  "noise_level": 0.05,
  "random_seed": 42
}
```

Wait for completion (~2-3 seconds)

### 2. Train Models
In API docs, click **"Try it out"** on `POST /api/model/train`

This will:
- Load generated data from database
- Engineer features
- Train supervised classifier
- Train anomaly detector
- Generate risk scores
- Wait for completion (~15-20 seconds)

### 3. View Dashboard
Open http://localhost:3000

You should see:
- Total consumers: 500
- Suspicious cases: ~75
- High risk cases: ~15-20
- Average risk score: ~35-45

### 4. Explore Data

**View Consumers**: Click "All Consumers" to browse all 500 consumers

**Consumer Details**: Click any consumer to see:
- Usage history chart
- Risk score breakdown
- Detailed reasoning
- Meter readings

**High-Risk Analytics**: View top risky consumers with explanations

## Troubleshooting

### Backend won't start
```bash
# Make sure you have activated virtual environment
source venv/bin/activate  # macOS/Linux

# Try:
pip install -r requirements.txt --upgrade
python -m uvicorn app.main:app --reload
```

### Frontend won't load
```bash
# Clear npm cache
npm cache clean --force
rm -rf node_modules package-lock.json
npm install
npm run dev
```

### Database errors
```bash
# Delete existing database and restart
rm electricity_theft.db  # or electricity_theft.db in Windows
python -m uvicorn app.main:app --reload
```

## Test the API Directly

### Generate Data
```bash
curl -X POST http://localhost:8000/api/mock-data/generate \
  -H "Content-Type: application/json" \
  -d '{
    "num_consumers": 100,
    "num_transformers": 5,
    "days_of_data": 30,
    "theft_ratio": 0.15
  }'
```

### Check Status
```bash
curl http://localhost:8000/api/mock-data/status
```

### Get Analytics Overview
```bash
curl http://localhost:8000/api/analytics/overview
```

### Get High-Risk Consumers (top 5)
```bash
curl http://localhost:8000/api/analytics/high-risk?limit=5
```

### Get Specific Consumer
```bash
curl http://localhost:8000/api/consumers/C00001
```

## System Components

1. **Mock Data Generator**: Creates realistic electricity consumption with theft patterns
2. **Feature Engineering**: Converts raw data into ML features
3. **ML Models**: Classifier + Anomaly Detector
4. **Risk Scoring**: Combined risk metric (0-100)
5. **FastAPI Backend**: RESTful API
6. **Next.js Dashboard**: Web UI for exploration

## Key Files

| File | Purpose |
|------|---------|
| `backend/ml/data_generator.py` | Mock data with context awareness |
| `backend/ml/feature_engineering.py` | Feature pipeline |
| `backend/ml/models.py` | ML models (classifier, anomaly) |
| `backend/ml/risk_scoring.py` | Combined risk scoring |
| `backend/app/main.py` | FastAPI application |
| `frontend/src/app/page.tsx` | Dashboard home page |
| `frontend/src/services/api.ts` | API client |

## Next Steps

1. **Modify Parameters** in `backend/app/core/config.py`:
   - Change number of consumers
   - Adjust theft ratio
   - Modify random seed

2. **Extend Features** in `backend/ml/feature_engineering.py`:
   - Add new derived features
   - Improve anomaly detection

3. **Tune Models** in `backend/ml/models.py`:
   - Adjust classifier parameters
   - Change anomaly detector contamination

4. **Real Data Integration**:
   - Replace `data_generator.py` with real API
   - Update database schema
   - Migrate to PostgreSQL

## Documentation

- Full README: See `../README.md`
- API Documentation: http://localhost:8000/docs
- Source Code: Organized in modular structure

## Support

Each module is well-documented with docstrings. Key files:
- `backend/ml/data_generator.py`: Explains theft patterns
- `backend/ml/risk_scoring.py`: Explains risk calculation
- `frontend/src/services/api.ts`: API endpoints reference

---

**Happy Detecting!** 🔍⚡

For detailed documentation, see the main README.md file.
