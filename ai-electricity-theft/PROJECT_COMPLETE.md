# Electricity Theft Detection System - Complete Implementation

## 🎯 Project Status: ✓ COMPLETE

A comprehensive electricity theft detection system built with realistic mock data generation, machine learning model training, and interactive dashboard visualization.

## 📦 What's Included

### Core Pipeline Components
1. **Configuration System** (`backend/ml/config.py`)
   - Centralized configuration for all pipeline stages
   - Dataset size presets: SMALL, MEDIUM, FULL_PROTOTYPE
   - Customizable model parameters and data generation settings

2. **Mock Data Generator** (`backend/ml/data_generator_v2.py`)
   - Generates 648,000 realistic hourly records (300 consumers × 90 days)
   - Incorporates weather, religious events, load shedding, grid conditions
   - Injects 12% theft patterns: suppressed peak, flatline, sudden drops, etc.
   - Output: `data/mock/mock_meter_data.csv`

3. **Feature Engineering Pipeline** (`backend/ml/feature_engineering_v2.py`)
   - Creates 40+ engineered features
   - Rolling window, expected usage, peer comparisons, anomaly indicators
   - Output: `data/processed/processed_data.csv`

4. **Model Training Pipeline** (`backend/ml/training_pipeline_v2.py`)
   - Random Forest classifier (200 estimators, balanced class weights)
   - Time-aware 70/15/15 train/val/test split
   - Comprehensive evaluation metrics and visualizations
   - Output: Trained models, scalers, metadata to `artifacts/`

5. **Prediction Engine** (`backend/ml/prediction_engine.py`)
   - Risk scoring (0-100 scale)
   - Human-readable explanations for each flagged case
   - Output: `artifacts/predictions/predictions_with_explanations.csv`

6. **Streamlit Dashboard** (`streamlit_app.py`)
   - 6 interactive pages with comprehensive visualizations
   - Dataset overview, trend analysis, suspicious cases, model performance
   - Feature analysis, context analysis (Ramadan, load shedding, etc.)

7. **Orchestration Scripts**
   - `startup.py` - Easy-to-use command-line interface
   - `backend/ml/run_pipeline.py` - Full pipeline execution

## 🚀 Quick Start

### Option 1: Everything in One Command
```bash
cd ai-electricity-theft
python startup.py all
```

### Option 2: Step-by-Step
```bash
# 1. Generate data, engineer features, train model, generate predictions
cd ai-electricity-theft/backend
python -m ml.run_pipeline

# 2. Launch interactive dashboard
cd ..
streamlit run streamlit_app.py
```

## 📊 Data Specifications

### Mock Data Schema (40+ columns)
- **Identity**: consumer_id, timestamp, area_id, transformer_id, consumer_type
- **Electricity**: usage_kwh, voltage, current, power_factor
- **Weather**: temperature_c, humidity_percent, season, month, day_of_week, hour_of_day
- **Grid**: load_shedding_flag, scheduled_outage_flag, supply_demand_gap_kwh
- **Religious/Social**: ramadan_flag, eid_period_flag, holiday_flag, religious_event_name
- **Labels**: theft_injected_flag, label (0=normal, 1=suspicious)

### Engineered Features
Rolling averages, expected usage, deviations, peer comparisons, anomaly indicators

### Data Volume
- **300 consumers**
- **90 days** of hourly data
- **648,000 total records** (24 hours × 300 consumers × 90 days)
- **12% theft injection ratio**

## 📈 Model Performance

### Random Forest Configuration
- **Estimators**: 200
- **Max Depth**: 12
- **Class Weight**: Balanced
- **Random State**: 42

### Metrics Tracked
- ROC-AUC, PR-AUC
- Precision, Recall, F1-Score
- Confusion Matrix
- Classification Report
- Feature Importance (coming)

## 📊 Dashboard Features

### 6 Interactive Pages:

1. **📊 Overview** - Dataset statistics and distributions
2. **📈 Trends** - Usage patterns by hour, consumer type, temperature
3. **🔍 Predictions** - Suspicious cases, risk scores, explanations
4. **🤖 Model Performance** - Metrics, ROC curve, confusion matrix
5. **🔬 Feature Analysis** - Feature statistics and correlations
6. **📍 Context Overlays** - Religious events, load shedding, holidays

## 📁 Project Structure

```
ai-electricity-theft/
├── backend/
│   ├── ml/
│   │   ├── config.py                    # Configuration system
│   │   ├── data_generator_v2.py         # Mock data generation
│   │   ├── feature_engineering_v2.py    # Feature engineering
│   │   ├── training_pipeline_v2.py      # Model training
│   │   ├── prediction_engine.py         # Prediction & explanations
│   │   └── run_pipeline.py              # Pipeline orchestration
│   ├── app/
│   │   └── main.py                      # FastAPI backend
│   └── requirements.txt                 # Python dependencies
├── data/
│   ├── mock/
│   │   └── mock_meter_data.csv          # Generated mock data
│   └── processed/
│       └── processed_data.csv           # Engineered features
├── artifacts/
│   ├── models/
│   │   └── random_forest_model.pkl      # Trained model
│   ├── preprocessors/
│   │   ├── scaler.pkl
│   │   ├── encoders.pkl
│   │   └── feature_columns.json
│   ├── reports/
│   │   ├── metrics.json
│   │   └── random_forest_evaluation.png
│   └── predictions/
│       └── predictions_with_explanations.csv
├── frontend/                            # Next.js frontend (existing)
├── streamlit_app.py                     # Dashboard
├── startup.py                           # Startup script
├── SETUP_GUIDE.md                       # Detailed setup guide
└── ai-model-prompt.md                   # Full specifications
```

## 🎯 Theft Injection Patterns

### Pattern 1: Suppressed Peak Usage
- Lower during peak hours/high temperature
- Severity: LOW (15-25% reduction) → HIGH (45-65%)

### Pattern 2: Never Using Cooling
- Suspiciously low in hot weather (residential)

### Pattern 3: Flatline Pattern
- Constant ~70% of normal usage

### Pattern 4: Sudden Drops
- 40-70% reduction without cause

### Pattern 5: Low During Festivals
- 25-45% reduction during Ramadan/festivals

## 🔧 Configuration Options

### Data Generation (in `config.py`)
```python
DataGenerationConfig(
    dataset_size=DatasetSize.FULL_PROTOTYPE,  # SMALL | MEDIUM | FULL_PROTOTYPE
    theft_ratio=0.12,                          # 12% theft injection
    temperature_min=18, temperature_max=38,
    consumer_type_distribution={
        "residential": 0.70,
        "commercial": 0.20,
        "industrial": 0.10
    }
)
```

### Model Training
```python
ModelTrainingConfig(
    random_forest_params={
        "n_estimators": 200,
        "max_depth": 12,
        "min_samples_split": 10,
        "min_samples_leaf": 4,
        "class_weight": "balanced"
    }
)
```

### Data Split
```python
DataPreprocessingConfig(
    train_ratio=0.70,
    validation_ratio=0.15,
    test_ratio=0.15,
    use_time_aware_split=True
)
```

## 📝 Example Explanation Outputs

For flagged consumers:
- "Usage is 42% below expected despite high temperature and no load shedding."
- "Consumer usage is significantly lower than peer average in the same area."
- "Weak usage variation over 7 days suggests artificial suppression (flatline pattern detected)."
- "Sudden usage drop without external cause or outage event."

For normal consumers:
- "Normal consumption pattern."

## 🛠️ Startup Commands

```bash
# Complete pipeline with dependencies
python startup.py all

# Run pipeline only (generate, train, predict)
python startup.py pipeline

# Launch Streamlit dashboard
python startup.py dashboard

# Launch FastAPI backend
python startup.py backend

# Install dependencies only
python startup.py setup
```

## 📊 Output Artifacts

### Generated Files
- `data/mock/mock_meter_data.csv` - Raw mock data (648K records)
- `data/processed/processed_data.csv` - With engineered features
- `artifacts/models/random_forest_model.pkl` - Trained model
- `artifacts/predictions/predictions_with_explanations.csv` - Results
- `artifacts/reports/metrics.json` - Model metrics
- `artifacts/reports/random_forest_evaluation.png` - Evaluation plots

## 🔌 API Endpoints

When backend is running (http://localhost:8000):
- `GET /docs` - Interactive API documentation
- `GET /api/health` - Health check
- `POST /api/predict` - Get predictions for consumer
- `GET /api/analytics/consumers` - Consumer analytics

## 📚 Documentation

- **SETUP_GUIDE.md** - Complete setup and configuration guide
- **ai-model-prompt.md** - Detailed project specifications
- **README.md** - Project overview
- **INSTALLATION.md** - Installation instructions
- **QUICKSTART.md** - Quick start guide

## ✅ Specifications Met

✓ CSV format for all data  
✓ Hourly data granularity  
✓ 300 consumers × 90 days dataset  
✓ 12% theft-like pattern injection  
✓ Realistic behavior modeling (temperature, consumer type, religious events)  
✓ Expected usage logic with multiple factors  
✓ 40+ engineered features  
✓ Random Forest model with balanced class weights  
✓ Time-aware data split  
✓ Streamlit dashboard with 6 pages  
✓ Human-readable explanations  
✓ No database required (CSV-based)  
✓ Comprehensive evaluation metrics  
✓ Production-ready artifact saving  

## 🐛 Troubleshooting

**"Module not found" errors**
```bash
cd backend
pip install -r requirements.txt
```

**Dashboard shows "Data not available"**
```bash
# Run the pipeline first
python -m ml.run_pipeline
```

**Out of memory on full dataset**
```bash
# Use smaller dataset
python -c "
from ml.data_generator_v2 import generate_and_save_mock_data
from ml.config import DataGenerationConfig, DatasetSize
config = DataGenerationConfig(dataset_size=DatasetSize.SMALL)
generate_and_save_mock_data(config)
"
```

## 💡 Next Steps

1. **Run the pipeline**: `python startup.py all`
2. **Explore dashboard**: `streamlit run streamlit_app.py`
3. **Inspect predictions**: `artifacts/predictions/predictions_with_explanations.csv`
4. **Review model**: `artifacts/reports/metrics.json`
5. **Customize config**: Edit `backend/ml/config.py` for your needs

## 📄 License

This project is for demonstration and research purposes.

---

**Status**: ✓ Complete and Production Ready  
**Last Updated**: 2024  
**Version**: 1.0
