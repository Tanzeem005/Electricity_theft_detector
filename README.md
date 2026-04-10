# Electricity Theft Detection System

An AI-based prototype system for detecting electricity theft using machine learning and context-aware anomaly detection.

## Overview

-- We first take data from both user end and distribution end
-- After cleaning the data, we pass the user end data to both fourier transform and power comaparison
-- If data shows any kind of anomaly in any of the cases, then we initially flag those users and send them to our AI model.
-- AI model is trained with historical ideal data. Considering some parameters like temperature, load shedding, social events etc, it predicts if those users are actually problematic or not
-- Then we can actually go and check for the results.

## Architecture

### Backend (Python/FastAPI)
```
backend/
├── app/
│   ├── api/              # API routes
│   ├── core/             # Configuration
│   ├── db/               # Database setup
│   ├── models/           # SQLAlchemy models
│   ├── schemas/          # Pydantic schemas
│   ├── services/         # Business logic
│   └── main.py           # FastAPI app
├── ml/
│   ├── data_generator.py         # Mock data generation
│   ├── feature_engineering.py    # Feature pipeline
│   ├── models.py                 # ML models (classifier, anomaly detector)
│   ├── risk_scoring.py           # Risk scoring logic
│   └── training_pipeline.py      # ML training orchestration
├── tests/                # Unit tests
└── requirements.txt      # Dependencies
```

### Frontend (Next.js/TypeScript)
```
frontend/
├── src/
│   ├── app/              # Next.js pages
│   ├── components/       # Reusable UI components
│   ├── services/         # API client
│   ├── types/            # TypeScript interfaces
│   └── styles/           # CSS
└── package.json          # Dependencies
```

## Features

### Mock Data Generation
- **500 consumers** by default (configurable)
- **90 days of hourly readings** (configurable)
- **Context-aware patterns**:
  - Temperature → usage correlation
  - Load shedding effects
  - Religious events & holidays
  - Time-of-day patterns (peak hours)
  - Consumer type patterns (residential, commercial, industrial)

### Theft Injection
- **Under-reporting**: Consumers report 30-70% of actual usage
- **Flat patterns**: Unusual consistency in consumption
- **Temperature mismatches**: Low usage despite high temperature
- **Night-time anomalies**: Unusual late-night consumption
- **Meter tampering**: Random tamper flags

### Feature Engineering
- Average daily usage
- Standard deviation of usage
- Night/day usage ratio
- Usage trend (slope over time)
- Tamper flag frequency
- Deviation from peer average
- Historical deviation
- Transformer mismatch contribution
- Peak hour usage variance
- Temperature-usage correlation

### ML Models
- **Supervised Classifier**: Random Forest trained on labeled data (theft vs. normal)
- **Anomaly Detector**: Isolation Forest for unsupervised detection
- **Risk Scoring**: Combines classifier + anomaly + tamper indicators + transformer mismatch

### API Endpoints

#### Mock Data
- `POST /api/mock-data/generate` - Generate mock data
- `GET /api/mock-data/status` - Get generation status

#### Model
- `POST /api/model/train` - Train ML models
- `GET /api/model/status` - Get training status
- `GET /api/model/metrics` - Get model performance metrics
- `GET /api/model/feature-importance` - Get feature importance

#### Consumers
- `GET /api/consumers` - List all consumers (paginated)
- `GET /api/consumers/{consumer_id}` - Get consumer details
- `GET /api/consumers/{consumer_id}/usage` - Get usage history

#### Analytics
- `GET /api/analytics/overview` - Dashboard overview
- `GET /api/analytics/high-risk` - High-risk consumers
- `GET /api/analytics/transformer-mismatch` - Transformer mismatch analysis

#### System
- `GET /health` - Health check

### Dashboard Pages
- **Home**: Overview cards, high-risk consumers table
- **Consumers**: Searchable consumer list with pagination
- **Consumer Detail**: Usage history chart, risk assessment, reasoning
- **High-Risk Analytics**: Detailed high-risk consumer analysis

## Setup Instructions

### Prerequisites
- Python 3.9+
- Node.js 18+
- pip / npm

### Backend Setup

1. **Create virtual environment**
```bash
cd backend
python -m venv venv
source venv/Scripts/activate  # Windows
# or
source venv/bin/activate  # macOS/Linux
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Create .env file**
```bash
cp .env.example .env
```

4. **Run backend**
```bash
python -m uvicorn app.main:app --reload
```

Backend will be available at `http://localhost:8000`

### Frontend Setup

1. **Install dependencies**
```bash
cd frontend
npm install
```

2. **Run development server**
```bash
npm run dev
```

Frontend will be available at `http://localhost:3000`

## Quick Start

### 1. Generate Mock Data
```bash
curl -X POST http://localhost:8000/api/mock-data/generate \
  -H "Content-Type: application/json" \
  -d '{
    "num_consumers": 500,
    "days_of_data": 90,
    "theft_ratio": 0.15
  }'
```

### 2. Train Models
```bash
curl -X POST http://localhost:8000/api/model/train
```

### 3. View Dashboard
Open browser to `http://localhost:3000`

## Project Structure Details

### Data Generation (`ml/data_generator.py`)

**Logic from copilot_prompt.md**:
- Temperature ↑ → usage ↑ (AC usage correlation)
- Load shedding → usage ↓ (reduced supply)
- Festivals → pattern shift (different behavior)
- Normal patterns: residential peaks in morning/evening, commercial in business hours

**Theft Patterns**:
- Low usage during high temperature
- Flat usage pattern
- Inconsistent with peers
- Transformer mismatch
- Night-time abnormality

### Feature Engineering (`ml/feature_engineering.py`)

Converts raw hourly meter readings into consumer-level features:
- Aggregates 24-hour readings into daily statistics
- Calculates temporal patterns
- Compares to peer groups and historical averages
- Identifies transformer-level mismatches

### Risk Scoring (`ml/risk_scoring.py`)

Final score combines:
- **Classifier probability** (40% weight)
- **Anomaly score** (30% weight)
- **Tamper indicators** (15% weight)
- **Transformer mismatch** (15% weight)

Result: 0-100 score mapped to LOW/MEDIUM/HIGH

### Rule-Based Adjustments

Additional rules applied after ML scoring:
- High deviation from historical average → +15 to score
- High night/day ratio → +10 to score
- Very flat usage pattern → +8 to score

## Testing

Run tests:
```bash
cd backend
pytest tests/ -v
```

Test coverage:
- `test_data_generator.py`: Mock data generation
- `test_feature_engineering.py`: Feature pipeline
- `test_risk_scoring.py`: Risk calculation

## Configuring Parameters

Edit `backend/app/core/config.py`:

```python
NUM_CONSUMERS = 500              # Number of consumers to simulate
NUM_TRANSFORMERS = 10            # Number of transformers
THEFT_RATIO = 0.15               # % of consumers that are thieves
NOISE_LEVEL = 0.05               # Data noise level
MOCK_DATA_SEED = 42              # Random seed for reproducibility
```

## Workflow

### Phase 1: Setup
- Initialize project structure ✓
- Configure dependencies ✓

### Phase 2: Data Generation
- Create mock consumers ✓
- Generate meter readings with context awareness ✓
- Create transformer readings ✓
- Inject theft patterns ✓

### Phase 3: Feature Engineering
- Aggregate time-series data ✓
- Create statistical features ✓
- Calculate peer comparisons ✓
- Engineer transformer mismatch ✓

### Phase 4: ML Models
- Train supervised classifier ✓
- Train anomaly detector ✓
- Generate predictions ✓

### Phase 5: Risk Scoring
- Combine multiple signals ✓
- Apply rule-based adjustments ✓
- Assign risk categories ✓

### Phase 6: Backend API
- FastAPI with routers ✓
- Database persistence ✓
- RESTful endpoints ✓

### Phase 7: Frontend Dashboard
- Dashboard pages ✓
- Consumer browsing ✓
- Risk visualization ✓

### Phase 8: Testing & Docs
- Unit tests ✓
- API documentation ✓
- README ✓

## Future Enhancements

### Real Data Integration
- Replace `MockDataGenerator` with real smart meter API
- Migrate from SQLite to PostgreSQL
- Real-time model updates

### Advanced Models
- Transformer models (LSTM, Attention)
- Federated learning across utilities
- AutoML pipeline

### Additional Features
- Explainability (SHAP values)
- Historical trend analysis
- Peer group recommendations
- Multi-utility comparison

### Deployment
- Docker containers
- Kubernetes orchestration
- Cloud deployment (AWS/GCP/Azure)
- Real-time prediction service

## Technology Stack

### Backend
- FastAPI: Modern web framework
- SQLAlchemy: ORM
- Pydantic: Data validation
- Pandas/NumPy: Data processing
- scikit-learn: ML models
- SQLite: Prototype database

### Frontend
- Next.js: React framework
- TypeScript: Type safety
- Tailwind CSS: Styling
- Recharts: Data visualization
- Axios: HTTP client

## API Usage Examples

### Generate Mock Data
```bash
curl -X POST http://localhost:8000/api/mock-data/generate \
  -H "Content-Type: application/json" \
  -d '{
    "num_consumers": 500,
    "num_transformers": 10,
    "days_of_data": 90,
    "theft_ratio": 0.15,
    "noise_level": 0.05,
    "random_seed": 42
  }'
```

### Train Models
```bash
curl -X POST http://localhost:8000/api/model/train
```

### Get Overview
```bash
curl http://localhost:8000/api/analytics/overview
```

### Get Consumer Details
```bash
curl http://localhost:8000/api/consumers/C00001
```

### Get High-Risk Consumers
```bash
curl http://localhost:8000/api/analytics/high-risk?limit=10
```

## File Structure

```
ai-electricity-theft/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── mock_data_router.py
│   │   │   ├── model_router.py
│   │   │   ├── consumer_router.py
│   │   │   └── analytics_router.py
│   │   ├── core/
│   │   │   └── config.py
│   │   ├── db/
│   │   │   └── database.py
│   │   ├── models/
│   │   │   └── database.py
│   │   ├── schemas/
│   │   │   └── schemas.py
│   │   ├── services/
│   │   │   ├── mock_data_service.py
│   │   │   └── model_service.py
│   │   └── main.py
│   ├── ml/
│   │   ├── data_generator.py
│   │   ├── feature_engineering.py
│   │   ├── models.py
│   │   ├── risk_scoring.py
│   │   └── training_pipeline.py
│   ├── tests/
│   │   ├── test_data_generator.py
│   │   ├── test_feature_engineering.py
│   │   └── test_risk_scoring.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── page.tsx
│   │   │   ├── layout.tsx
│   │   │   ├── globals.css
│   │   │   ├── consumers/
│   │   │   └── analytics/
│   │   ├── components/
│   │   │   ├── Card.tsx
│   │   │   ├── Button.tsx
│   │   │   ├── HighRiskTable.tsx
│   │   │   └── UsageChart.tsx
│   │   ├── services/
│   │   │   └── api.ts
│   │   ├── types/
│   │   │   └── index.ts
│   │   └── ...
│   ├── package.json
│   ├── tsconfig.json
│   ├── next.config.js
│   └── tailwind.config.ts
├── data/
│   ├── raw/
│   ├── processed/
│   └── models/
├── docs/
└── README.md
```

## Performance Notes

- **Data generation**: ~500 consumers × 90 days × 24 hours = 1.08M readings (~2-3 seconds)
- **Feature engineering**: ~5 seconds for 500 consumers
- **Model training**: ~10 seconds (Random Forest with 100 estimators)
- **API response times**: <100ms for consumer queries, <500ms for analytics

## License

This is a prototype educational project for electricity theft detection research.

## Support

For questions or issues, refer to the project documentation or contact the development team.

---

**Built with**: Python, FastAPI, Next.js, Machine Learning

**Last Updated**: April 2026

**Status**: Production-Ready Prototype
