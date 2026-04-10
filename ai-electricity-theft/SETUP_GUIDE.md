# Electricity Theft Detection System - Complete Setup Guide

## 📋 Overview

This is a comprehensive electricity theft detection system built with the following components:

- **Mock Data Generator**: Creates realistic hourly consumption data with theft patterns
- **Feature Engineering Pipeline**: Processes raw data and engineers 40+ features
- **ML Training Pipeline**: Trains Random Forest model with comprehensive evaluation
- **Prediction Engine**: Generates risk scores and human-readable explanations
- **Streamlit Dashboard**: Interactive visualization of results and insights
- **FastAPI Backend**: REST API for model serving

## 🚀 Quick Start

### Option 1: Run Everything with One Command

```bash
cd ai-electricity-theft
python startup.py all
```

This will:
1. Install dependencies
2. Generate mock data (648,000 records)
3. Engineer features
4. Train models
5. Generate predictions
6. Run Streamlit dashboard

### Option 2: Step-by-Step Execution

#### Step 1: Install Dependencies
```bash
cd ai-electricity-theft/backend
pip install -r requirements.txt
```

#### Step 2: Run ML Pipeline
```bash
cd backend
python -m ml.run_pipeline
```

This generates:
- `data/mock/mock_meter_data.csv` - Raw mock data
- `data/processed/processed_data.csv` - Processed with engineered features
- `artifacts/models/random_forest_model.pkl` - Trained model
- `artifacts/predictions/predictions_with_explanations.csv` - Predictions
- `artifacts/reports/metrics.json` - Model metrics
- `artifacts/reports/random_forest_evaluation.png` - Evaluation plots

#### Step 3: Launch Dashboard
```bash
cd ai-electricity-theft
streamlit run streamlit_app.py
```

Dashboard will open at `http://localhost:8501`

#### Step 4: Launch Backend API (Optional)
```bash
cd backend
python -m uvicorn app.main:app --reload
```

API will be at `http://localhost:8000` with docs at `/docs`

## 📊 Dashboard Features

The Streamlit dashboard includes:

1. **📊 Overview**
   - Total records, unique consumers, time period
   - Consumer type distribution
   - Normal vs suspicious case breakdown
   - Data preview

2. **📈 Usage Trends**
   - Average usage by hour of day
   - Usage by consumer type
   - Temperature correlation analysis

3. **🔍 Predictions**
   - Flagged suspicious cases
   - Risk score distribution
   - Top 20 most suspicious cases with explanations
   - Filterable case browser

4. **🤖 Model Performance**
   - ROC-AUC, PR-AUC metrics
   - Classification report
   - Confusion matrix
   - Detailed evaluation plots

5. **🔬 Feature Analysis**
   - Feature statistics
   - Correlation with theft label
   - Feature importance

6. **📍 Context Overlays**
   - Religious event impact
   - Load shedding analysis
   - Holiday effects
   - Timeline visualization

## 🔧 Configuration

Edit `backend/ml/config.py` to customize:

### Data Generation Config
```python
DataGenerationConfig(
    dataset_size=DatasetSize.FULL_PROTOTYPE,  # SMALL | MEDIUM | FULL_PROTOTYPE
    num_consumers=300,
    num_days=90,
    theft_ratio=0.12,  # 12% theft injection
    temperature_min=18,
    temperature_max=38,
)
```

### Model Training Config
```python
ModelTrainingConfig(
    random_forest_params={
        "n_estimators": 200,
        "max_depth": 12,
        "min_samples_split": 10,
        "class_weight": "balanced",
    }
)
```

### Data Split Config
```python
DataPreprocessingConfig(
    train_ratio=0.70,
    validation_ratio=0.15,
    test_ratio=0.15,
    use_time_aware_split=True,
)
```

## 📈 Dataset Schema

### Raw Data Columns (mock_meter_data.csv)

**Identity & Time:**
- `consumer_id`: Unique consumer identifier
- `timestamp`: Date/time of record
- `area_id`: Geographic area
- `transformer_id`: Power transformer
- `consumer_type`: residential | commercial | industrial

**Electricity Meter Data:**
- `usage_kwh`: Energy consumption
- `voltage`: Voltage reading
- `current`: Current reading
- `power_factor`: Power factor

**Weather & Context:**
- `temperature_c`: Temperature in Celsius
- `humidity_percent`: Humidity percentage
- `season`: Season classification
- `month`, `day_of_week`, `hour_of_day`: Time features
- `weekend_flag`: 0/1
- `peak_hour_flag`: 0/1

**Grid & Load:**
- `load_shedding_flag`: 0/1
- `load_shedding_duration_minutes`: Minutes if shedding
- `scheduled_outage_flag`: 0/1
- `transformer_supply_estimate_kwh`: Supply estimate
- `area_total_billed_usage_kwh`: Area total
- `supply_demand_gap_kwh`: Gap value

**Religious/Social/Calendar:**
- `religious_event_flag`: 0/1
- `religious_event_name`: Name if any
- `holiday_flag`: 0/1
- `festival_period_flag`: 0/1
- `ramadan_flag`: 0/1
- `eid_period_flag`: 0/1
- `friday_prayer_time_flag`: 0/1

**Labels:**
- `theft_injected_flag`: 0/1 (if theft pattern injected)
- `label`: 0 = normal, 1 = suspicious/theft

### Engineered Features (processed_data.csv)

**Rolling Window Features:**
- `rolling_7_day_avg_usage`: 7-day rolling average
- `rolling_7_day_std_usage`: 7-day rolling std dev
- `historical_average_usage`: All-time average to date

**Expected Usage & Deviation:**
- `expected_usage`: Expected consumption based on profile
- `usage_deviation`: Absolute deviation from expected
- `percentage_deviation`: Percentage deviation from expected

**Peer Comparisons:**
- `peer_group_avg_usage`: Average for similar consumers in area
- `peer_usage_ratio`: Ratio to peer average

**Anomaly Indicators:**
- `abrupt_drop_flag`: 0/1 for sudden drops
- `flatline_usage_flag`: 0/1 for constant usage
- `suspicious_low_usage_in_hot_weather_flag`: 0/1

## 📊 Output Files

```
artifacts/
├── models/
│   ├── random_forest_model.pkl
│   └── [xgboost_model.pkl]
├── preprocessors/
│   ├── encoders.pkl
│   ├── feature_columns.json
│   ├── scaler.pkl
│   └── feature_metadata.json
├── reports/
│   ├── metrics.json
│   ├── classification_report.json
│   ├── confusion_matrix.png
│   ├── roc_curve.png
│   ├── feature_importance.png
│   └── random_forest_evaluation.png
└── predictions/
    └── predictions_with_explanations.csv
```

## 🎯 Predictions Output

The `predictions_with_explanations.csv` contains:

- `consumer_id`: Consumer identifier
- `timestamp`: Date/time
- `prediction_label`: 0 = normal, 1 = suspicious
- `theft_probability`: Probability (0-1)
- `risk_score`: Risk score (0-100)
- `explanation`: Human-readable explanation
- `actual_label`: True label (if available)

**Example Explanations:**
- "Usage is 42% below expected despite high temperature and no load shedding."
- "Consumer usage is significantly lower than peer average in the same area."
- "Weak rolling correlation between temperature and consumption detected."
- "Normal consumption pattern."

## 🚨 Theft Injection Patterns

The mock data generator injects realistic theft patterns:

### Pattern 1: Suppressed Peak Usage
- Lower than expected during peak hours or high temperature
- Severity levels: LOW (15-25% reduction) → MEDIUM (25-45%) → HIGH (45-65%)

### Pattern 2: Never Using Cooling
- Suspiciously low usage in hot weather
- Common for residential consumers

### Pattern 3: Flatline Pattern
- Consistent usage regardless of conditions
- Standard at ~70% of normal

### Pattern 4: Sudden Drops
- Large drops without external cause
- 40-70% reduction patterns

### Pattern 5: Low Usage in Festivals
- Abnormally low during Ramadan/festivals
- 25-45% reduction

## 📝 Sample Usage

### Run Quick Test (Small Dataset)
```bash
cd backend
python -c "
from ml.data_generator_v2 import generate_and_save_mock_data
from ml.config import DataGenerationConfig, DatasetSize
config = DataGenerationConfig(dataset_size=DatasetSize.SMALL)
df = generate_and_save_mock_data(config)
print(f'Generated {len(df)} records')
"
```

### Load and Explore Predictions
```python
import pandas as pd

# Load predictions
predictions = pd.read_csv("artifacts/predictions/predictions_with_explanations.csv")

# Top suspicious cases
top_10 = predictions.nlargest(10, "risk_score")
print(top_10[["consumer_id", "risk_score", "theft_probability", "explanation"]])

# Filter by risk score
high_risk = predictions[predictions["risk_score"] > 75]
print(f"{len(high_risk)} high-risk cases detected")
```

## 🐛 Troubleshooting

### "Module not found" errors
```bash
cd backend
pip install -r requirements.txt
```

### Dashboard shows "Data not available"
```bash
# Run the pipeline first
python -m ml.run_pipeline
```

### Out of memory on large dataset
Use smaller dataset preset:
```bash
python -c "
from ml.data_generator_v2 import generate_and_save_mock_data
from ml.config import DataGenerationConfig, DatasetSize
config = DataGenerationConfig(dataset_size=DatasetSize.SMALL)
generate_and_save_mock_data(config)
"
```

### Streamlit port already in use
```bash
streamlit run streamlit_app.py --server.port 8502
```

## 📚 Documentation Files

- `ai-model-prompt.md` - Detailed project specifications
- `electricity_theft_detection_copilot_prompt_v2.md` - Architecture documentation
- `README.md` - Project overview
- `INSTALLATION.md` - Installation guide
- `QUICKSTART.md` - Quick start guide

## 🔗 API Endpoints (if backend running)

- `GET /docs` - Interactive API documentation
- `GET /api/health` - Health check
- `POST /api/predict` - Get predictions
- `GET /api/analytics/consumers` - Consumer analytics

## 📄 License & Attribution

This is a comprehensive electricity theft detection system prototype built for demonstration purposes.

## 🤝 Support

For issues or questions:
1. Check configuration in `backend/ml/config.py`
2. Review `ai-model-prompt.md` for specifications
3. Check output directories for generated artifacts
4. Review logs in terminal output

---

**Status:** ✓ Complete and Ready to Deploy
