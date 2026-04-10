"""
Central configuration file for the electricity theft detection project.
Follows specifications from ai-model-prompt.md
"""

from dataclasses import dataclass, field
from typing import Dict, List
from enum import Enum


class DatasetSize(Enum):
    """Dataset size presets for different development/testing scenarios."""
    SMALL = "small"
    MEDIUM = "medium"
    FULL_PROTOTYPE = "full_prototype"


class ConsumerType(Enum):
    """Consumer type categories."""
    RESIDENTIAL = "residential"
    COMMERCIAL = "commercial"
    INDUSTRIAL = "industrial"


class TheftSeverity(Enum):
    """Theft severity levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass
class DataGenerationConfig:
    """Configuration for mock data generation."""
    random_seed: int = 42
    dataset_size: DatasetSize = DatasetSize.FULL_PROTOTYPE
    
    # Size presets
    size_presets: Dict[str, Dict[str, int]] = field(default_factory=lambda: {
        "small": {"num_consumers": 50, "num_days": 30},
        "medium": {"num_consumers": 150, "num_days": 60},
        "full_prototype": {"num_consumers": 300, "num_days": 90},
    })
    
    # Derived from size preset
    @property
    def num_consumers(self) -> int:
        return self.size_presets[self.dataset_size.value]["num_consumers"]
    
    @property
    def num_days(self) -> int:
        return self.size_presets[self.dataset_size.value]["num_days"]
    
    # Time configuration
    frequency: str = "hourly"  # hourly records
    
    # Theft injection
    theft_ratio: float = 0.12  # 12% of records should have theft patterns
    theft_severity: TheftSeverity = TheftSeverity.MEDIUM
    
    # Weather/environmental ranges
    temperature_min: float = 18.0  # Celsius
    temperature_max: float = 38.0  # Celsius
    humidity_min: float = 40.0  # Percent
    humidity_max: float = 95.0  # Percent
    
    # Consumer type distribution
    consumer_type_distribution: Dict[str, float] = field(default_factory=lambda: {
        "residential": 0.70,
        "commercial": 0.20,
        "industrial": 0.10,
    })


@dataclass
class ModelTrainingConfig:
    """Configuration for model training."""
    random_state: int = 42
    
    # Random Forest parameters
    random_forest_params: Dict = field(default_factory=lambda: {
        "n_estimators": 200,
        "max_depth": 12,
        "min_samples_split": 10,
        "min_samples_leaf": 4,
        "class_weight": "balanced",
        "random_state": 42,
    })
    
    # XGBoost parameters (if used)
    xgboost_params: Dict = field(default_factory=lambda: {
        "max_depth": 8,
        "learning_rate": 0.1,
        "n_estimators": 100,
        "subsample": 0.8,
        "colsample_bytree": 0.8,
        "random_state": 42,
    })


@dataclass
class DataPreprocessingConfig:
    """Configuration for data preprocessing."""
    # Train/test split ratios
    train_ratio: float = 0.70
    validation_ratio: float = 0.15
    test_ratio: float = 0.15
    
    # Use time-aware split (preferred) or stratified
    use_time_aware_split: bool = True
    
    # Preprocessing steps (ordered)
    preprocessing_steps: List[str] = field(default_factory=lambda: [
        "load_csv",
        "parse_timestamps",
        "sort_by_consumer_and_time",
        "create_calendar_features",
        "create_rolling_features",
        "create_expected_usage_feature",
        "create_deviation_features",
        "create_peer_comparison_features",
        "encode_categorical_columns",
        "split_train_test",
    ])


@dataclass
class OutputConfig:
    """Configuration for model outputs."""
    # Output directories
    artifacts_dir: str = "artifacts"
    models_dir: str = "artifacts/models"
    preprocessors_dir: str = "artifacts/preprocessors"
    reports_dir: str = "artifacts/reports"
    predictions_dir: str = "artifacts/predictions"
    
    # Generated files
    random_forest_model_file: str = "artifacts/models/random_forest_model.pkl"
    xgboost_model_file: str = "artifacts/models/xgboost_model.pkl"
    encoder_file: str = "artifacts/preprocessors/encoders.pkl"
    feature_columns_file: str = "artifacts/preprocessors/feature_columns.json"
    scaler_file: str = "artifacts/preprocessors/scaler.pkl"
    
    # Reports
    classification_report_file: str = "artifacts/reports/classification_report.json"
    confusion_matrix_file: str = "artifacts/reports/confusion_matrix.png"
    roc_curve_file: str = "artifacts/reports/roc_curve.png"
    feature_importance_file: str = "artifacts/reports/feature_importance.png"
    metrics_json_file: str = "artifacts/reports/metrics.json"
    
    # Predictions
    predictions_csv_file: str = "artifacts/predictions/predictions_with_explanations.csv"


@dataclass
class FeatureEngineeringConfig:
    """Configuration for feature engineering."""
    # Rolling window features (days)
    rolling_window_days: int = 7
    
    # Derived features to create
    derived_features: List[str] = field(default_factory=lambda: [
        "historical_average_usage",
        "rolling_7_day_avg_usage",
        "rolling_7_day_std_usage",
        "expected_usage",
        "usage_deviation",
        "percentage_deviation",
        "peer_group_avg_usage",
        "peer_usage_ratio",
        "temp_usage_sensitivity",
        "rolling_temp_usage_correlation",
        "abrupt_drop_flag",
        "flatline_usage_flag",
        "suspicious_low_usage_in_hot_weather_flag",
    ])


@dataclass
class ProjectConfig:
    """Top-level project configuration."""
    data_generation: DataGenerationConfig = field(default_factory=DataGenerationConfig)
    model_training: ModelTrainingConfig = field(default_factory=ModelTrainingConfig)
    preprocessing: DataPreprocessingConfig = field(default_factory=DataPreprocessingConfig)
    output: OutputConfig = field(default_factory=OutputConfig)
    feature_engineering: FeatureEngineeringConfig = field(default_factory=FeatureEngineeringConfig)
    
    # Data paths
    mock_data_csv: str = "data/mock/mock_meter_data.csv"
    raw_data_dir: str = "data/raw"
    processed_data_dir: str = "data/processed"


# Default configuration instance
DEFAULT_CONFIG = ProjectConfig()
