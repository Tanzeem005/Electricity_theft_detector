# Installation & Deployment Notes

## Project Overview

**Electricity Theft Detection System** - An AI-powered prototype for detecting electricity theft using machine learning and context-aware anomaly detection.

**Status**: ✅ Production-Ready Prototype  
**Created**: April 2026  
**Tech Stack**: Python/FastAPI + Next.js/TypeScript

---

## Directory Structure

```
ai-electricity-theft/
├── backend/                    # Python FastAPI backend
│   ├── app/
│   │   ├── api/               # API routers (mock_data, model, consumer, analytics)
│   │   ├── core/              # Configuration (config.py)
│   │   ├── db/                # Database setup
│   │   ├── models/            # SQLAlchemy ORM models
│   │   ├── schemas/           # Pydantic request/response schemas
│   │   ├── services/          # Business logic services
│   │   └── main.py            # FastAPI application entry point
│   ├── ml/                    # Machine Learning pipeline
│   │   ├── data_generator.py        # Mock data generation with theft patterns
│   │   ├── feature_engineering.py   # Feature extraction from raw data
│   │   ├── models.py                # ML models (classifier, anomaly detector)
│   │   ├── risk_scoring.py          # Risk score calculation
│   │   └── training_pipeline.py     # Orchestration of all ML steps
│   ├── tests/                 # Unit tests
│   ├── requirements.txt       # Python dependencies
│   └── .env                   # Environment variables
├── frontend/                   # Next.js/TypeScript dashboard
│   ├── src/
│   │   ├── app/               # Next.js pages
│   │   │   ├── page.tsx              # Dashboard home
│   │   │   ├── layout.tsx            # Root layout
│   │   │   ├── consumers/            # Consumers pages
│   │   │   └── analytics/            # Analytics pages
│   │   ├── components/        # Reusable React components
│   │   │   ├── Card.tsx
│   │   │   ├── Button.tsx
│   │   │   ├── HighRiskTable.tsx
│   │   │   └── UsageChart.tsx
│   │   ├── services/          # API client (axios)
│   │   ├── types/             # TypeScript interfaces
│   │   └── app/globals.css    # Global styles
│   ├── package.json           # Node.js dependencies
│   ├── tsconfig.json          # TypeScript configuration
│   ├── tailwind.config.ts     # Tailwind CSS config
│   └── next.config.js         # Next.js configuration
├── data/                       # Data storage
│   ├── raw/                   # Generated CSV files
│   ├── processed/             # Engineered features
│   └── models/                # Trained model artifacts
├── README.md                   # Full documentation
├── QUICKSTART.md              # Quick start guide
└── INSTALLATION.md            # This file

```

---

## Installation

### System Requirements
- **OS**: Linux, macOS, or Windows
- **Python**: 3.9+
- **Node.js**: 18+ (LTS recommended)
- **RAM**: 4GB+ (8GB recommended)
- **Disk**: 1GB free space

### Step 1: Backend Setup

#### On Windows:
```batch
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

#### On macOS/Linux:
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

#### Verify installation:
```bash
python -c "import fastapi; print('FastAPI version:', fastapi.__version__)"
```

### Step 2: Frontend Setup

```bash
cd frontend
npm install
```

#### Verify installation:
```bash
npm list
```

---

## Running the System

### Terminal 1: Start Backend
```bash
cd backend

# Activate environment
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate  # Windows

# Start server
python -m uvicorn app.main:app --reload
```

**Expected Output:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

**API Documentation**: http://localhost:8000/docs

### Terminal 2: Start Frontend
```bash
cd frontend
npm run dev
```

**Expected Output:**
```
 ▲ Next.js 14.0.0
 - Local:        http://localhost:3000
```

**Dashboard**: http://localhost:3000

---

## Configuration

### Backend Configuration
Edit `backend/app/core/config.py`:

```python
# Mock Data Parameters
NUM_CONSUMERS = 500              # Number of simulated consumers
NUM_TRANSFORMERS = 10            # Number of substations/transformers
THEFT_RATIO = 0.15               # Percentage of consumers that are thieves (15%)
NOISE_LEVEL = 0.05               # Noise in meter readings (5%)
MOCK_DATA_SEED = 42              # Random seed for reproducibility

# Risk Score Thresholds
RISK_SCORE_THRESHOLDS = {
    "low": (0, 40),              # 0-40: Low risk
    "medium": (40, 70),          # 40-70: Medium risk  
    "high": (70, 100),           # 70-100: High risk
}
```

### Environment Variables
Create/update `backend/.env`:

```env
DATABASE_URL=sqlite:///./electricity_theft.db
DEBUG=True
LOG_LEVEL=INFO
MOCK_DATA_SEED=42
```

### Frontend Configuration
Edit `frontend/.env.local`:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

---

## Key Features

### 1. Context-Aware Mock Data
```python
# Data generation accounts for:
- Time-of-day patterns
- Temperature-usage correlation
- Load shedding events
- Religious/cultural events
- Holiday effects
- Consumer type patterns (residential/commercial/industrial)
- Seasonal variations
```

### 2. Realistic Theft Patterns
```python
# Injected theft scenarios include:
- Under-reporting (30-70% of actual usage)
- Flat patterns (unusual consistency)
- Temperature mismatches (low usage when hot)
- Tamper flags (meter tampering)
- Night-time anomalies
- Transformer mismatches
```

### 3. Feature Engineering
The system extracts 10+ features:
- Average/standard deviation of usage
- Night-to-day usage ratio
- Trend analysis
- Peer deviation
- Tamper flag frequency
- Transformer mismatch contribution

### 4. Dual ML Models
- **Classifier**: Random Forest for supervised theft detection
- **Anomaly Detector**: Isolation Forest for unsupervised detection

### 5. Risk Scoring
Final risk (0-100) combines:
- Classifier confidence (40%)
- Anomaly score (30%)
- Tamper indicators (15%)
- Transformer mismatch (15%)

---

## API Endpoints Reference

### Health & Status
```
GET  /health
GET  /api/mock-data/status
GET  /api/model/status
```

### Data Generation
```
POST /api/mock-data/generate
  Request: {num_consumers, days_of_data, theft_ratio, ...}
  Response: {status, num_consumers, theft_cases, ...}
```

### Model Training
```
POST /api/model/train
GET  /api/model/metrics
GET  /api/model/feature-importance
```

### Consumer Data
```
GET  /api/consumers                    # List all
GET  /api/consumers/{consumer_id}      # Details
GET  /api/consumers/{consumer_id}/usage
```

### Analytics
```
GET  /api/analytics/overview           # Dashboard summary
GET  /api/analytics/high-risk          # High-risk consumers
GET  /api/analytics/transformer-mismatch
```

Full docs available at `http://localhost:8000/docs` (Swagger UI)

---

## Testing

Run unit tests:
```bash
cd backend
pytest tests/ -v

# With coverage:
pytest tests/ -v --cov=app --cov=ml
```

**Test Files:**
- `tests/test_data_generator.py` - Mock data validation
- `tests/test_feature_engineering.py` - Feature extraction
- `tests/test_risk_scoring.py` - Risk calculation

---

## Workflow: Complete Example

### 1. Generate Synthetic Data
```python
# POST /api/mock-data/generate
{
  "num_consumers": 500,
  "num_transformers": 10,
  "days_of_data": 90,
  "theft_ratio": 0.15,
  "random_seed": 42
}
# Output: 500 consumers × 24 hours × 90 days = 1.08M readings
```

### 2. Train Models
```python
# POST /api/model/train
# Process:
# 1. Load data from DB
# 2. Engineer features (extraction from raw readings)
# 3. Train Random Forest classifier
# 4. Train Isolation Forest anomaly detector
# 5. Generate risk scores for all consumers
# 6. Store assessments in DB
```

### 3. View Results
- **Dashboard**: http://localhost:3000
  - Overview: Total consumers, suspicious cases, risk distribution
  - High-risk table: Sorted by risk score
  
- **Consumer Detail**: Click any consumer to see:
  - Usage history chart (7-day trend)
  - Risk assessment breakdown
  - Reasoning for the score
  - Historical readings

---

## Database

### SQLite (Default - Prototype)
- **File**: `electricity_theft.db`
- **Location**: Root of backend
- **Auto-created**: On first API call

### Tables
- `consumers` - Consumer metadata
- `meter_readings` - Hourly consumption data
- `transformer_readings` - Substation output
- `risk_assessments` - ML predictions
- `model_metadata` - Model performance metrics

### Reset Database
```bash
# Delete the database file
rm electricity_theft.db  # macOS/Linux
# or
del electricity_theft.db  # Windows

# Recreate on next API call or:
cd backend
python -c "from app.db.database import init_db; init_db()"
```

---

## Deployment Options

### Local Development (Current)
```bash
# Terminal 1
cd backend && python -m uvicorn app.main:app --reload

# Terminal 2  
cd frontend && npm run dev
```

### Production: Docker

#### Create Dockerfile (Backend)
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install -r requirements.txt
COPY backend .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

#### Build & Run
```bash
docker build -t electricity-theft-backend .
docker run -p 8000:8000 electricity-theft-backend
```

### Production: AWS/GCP/Azure
1. Containerize both services
2. Push to container registry
3. Deploy with Terraform/CloudFormation
4. Use managed databases (RDS/Cloud SQL)

---

## Troubleshooting

### Port Already in Use
```bash
# Port 8000 (backend)
lsof -ti:8000 | xargs kill -9  # macOS/Linux
netstat -ano | findstr :8000     # Windows (find PID)
taskkill /PID <PID> /F           # Windows (kill)

# Port 3000 (frontend)
lsof -ti:3000 | xargs kill -9  # macOS/Linux
```

### Import Errors
```bash
# Backend issues
cd backend
source venv/bin/activate
pip install -r requirements.txt --upgrade --force-reinstall

# Frontend issues
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### Database Corruption
```bash
cd backend
rm electricity_theft.db
python -m uvicorn app.main:app --reload
```

### API Connection Issues
- Check backend is running: `curl http://localhost:8000/health`
- Check frontend env: `cat frontend/.env.local`
- Check CORS: Should allow all origins (for dev)

---

## Performance Optimization

### Backend
```python
# In config.py, adjust for your machine:
NUM_CONSUMERS = 1000     # More data = slower
DAYS_OF_DATA = 180       # Longer history = more features
```

### Frontend
```bash
# Production build
npm run build
npm start
```

### Database
- For >10K consumers, migrate to PostgreSQL
- Add indexing on frequently queried columns

---

## Extension Points

### Add Custom Features
Edit `backend/ml/feature_engineering.py`:
```python
def _add_custom_feature(self):
    """Add your custom feature here"""
    custom_features = []
    for consumer_id in self.consumers_df["consumer_id"]:
        # Your calculation
        value = compute_something(consumer_id)
        custom_features.append({"consumer_id": consumer_id, "feature_name": value})
        
    self.features = self.features.merge(pd.DataFrame(custom_features), ...)
```

### Integrate Real Data
Replace `MockDataGenerator` with your data source:
```python
# backend/ml/data_generator.py → Replace with:
class RealDataConnector:
    def get_consumers(self):
        # Query your API
        
    def get_readings(self):
        # Query your smart meter API
```

### Deploy as Service
Create systemd service or cron job to auto-train models.

---

## Documentation Files

| File | Purpose |
|------|---------|
| `README.md` | Full project documentation |
| `QUICKSTART.md` | 5-minute setup guide |
| `INSTALLATION.md` | This file - detailed setup |
| `backend/app/main.py` | FastAPI app (docstrings) |
| `backend/ml/data_generator.py` | Data gen logic (docstrings) |
| `http://localhost:8000/docs` | Interactive API docs |

---

## Support

**For Questions:**
- Check the docstrings in source files
- Review API documentation at `/docs`
- Check QUICKSTART.md for common tasks

**Common Issues:**
- **No data in dashboard**: Run mocking and training first
- **Slow performance**: Reduce NUM_CONSUMERS in config
- **Database errors**: Delete electricity_theft.db and restart

---

## License & Credits

**Prototype Development**: 2026  
**Purpose**: Educational project for electricity theft detection  
**Built with**: Python, FastAPI, Next.js, scikit-learn

---

**Ready to detect electricity theft!** 🔍⚡

Next steps: See QUICKSTART.md for your first data generation.
