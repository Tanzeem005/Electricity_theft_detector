"""
Feature engineering pipeline for electricity theft detection.
Processes raw data and creates engineered features.
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder
from pathlib import Path
from typing import Tuple, Dict, List
import pickle
import json
from ml.config import DEFAULT_CONFIG, FeatureEngineeringConfig


class FeatureEngineer:
    """Handles feature engineering for the electricity theft detection model."""
    
    def __init__(self, config: FeatureEngineeringConfig = None):
        self.config = config or DEFAULT_CONFIG.feature_engineering
        self.categorical_encoders = {}
        self.feature_columns = []
    
    def engineer_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Apply all feature engineering transformations."""
        print("Starting feature engineering...")
        
        # Make a copy to avoid modifying original
        df = df.copy()
        
        # Parse timestamps
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        
        # Sort for rolling calculations
        df = df.sort_values(["consumer_id", "timestamp"]).reset_index(drop=True)
        
        # Create calendar features (already in raw, but ensure they're correct)
        df = self._ensure_calendar_features(df)
        
        # Create rolling features (7-day window)
        df = self._create_rolling_features(df)
        
        # Create expected usage feature
        df = self._create_expected_usage_feature(df)
        
        # Create deviation features
        df = self._create_deviation_features(df)
        
        # Create peer comparison features
        df = self._create_peer_comparison_features(df)
        
        # Create anomaly indicators
        df = self._create_anomaly_indicators(df)
        
        # Encode categorical columns
        df = self._encode_categoricals(df)
        
        print(f"Feature engineering complete. Created {len(df)} records with {len(df.columns)} features.")
        
        return df
    
    def _ensure_calendar_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Ensure calendar features are properly created."""
        if "month" not in df.columns:
            df["month"] = df["timestamp"].dt.month
        if "day_of_week" not in df.columns:
            df["day_of_week"] = df["timestamp"].dt.dayofweek
        if "hour_of_day" not in df.columns:
            df["hour_of_day"] = df["timestamp"].dt.hour
        if "weekend_flag" not in df.columns:
            df["weekend_flag"] = (df["day_of_week"] >= 5).astype(int)
        
        return df
    
    def _create_rolling_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create rolling window features for each consumer."""
        print("Creating rolling features...")
        
        rolling_days = self.config.rolling_window_days
        
        # Group by consumer for rolling calculations
        for consumer_id in df["consumer_id"].unique():
            mask = df["consumer_id"] == consumer_id
            idx = df[mask].index
            
            # 7-day rolling average (168 hours)
            window = rolling_days * 24
            df.loc[idx, "rolling_7_day_avg_usage"] = (
                df.loc[idx, "usage_kwh"].rolling(window=window, min_periods=1).mean()
            )
            
            # 7-day rolling std
            df.loc[idx, "rolling_7_day_std_usage"] = (
                df.loc[idx, "usage_kwh"].rolling(window=window, min_periods=1).std().fillna(0)
            )
            
            # Historical average (whole history up to that point)
            df.loc[idx, "historical_average_usage"] = (
                df.loc[idx, "usage_kwh"].expanding().mean()
            )
        
        return df
    
    def _create_expected_usage_feature(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create expected usage based on consumer profile and conditions."""
        print("Creating expected usage feature...")
        
        # Start with historical average
        expected = df["historical_average_usage"].copy()
        
        # Adjust for hour of day (using historical hourly average)
        for hour in range(24):
            hour_mask = df["hour_of_day"] == hour
            consumer_hour_avg = df[hour_mask].groupby("consumer_id")["usage_kwh"].transform("mean")
            expected.loc[hour_mask] = expected.loc[hour_mask] * \
                                      (consumer_hour_avg.loc[hour_mask] / (df.loc[hour_mask, "historical_average_usage"] + 0.001))
        
        # Adjust for temperature (hot weather increases residential usage)
        temp_effect = 1.0 + (df["temperature_c"] - 25) * 0.04
        temp_effect.loc[df["consumer_type"] == "industrial"] = 1.0  # Industrial not affected
        expected = expected * temp_effect
        
        # Adjust for load shedding
        expected.loc[df["load_shedding_flag"] == 1] *= 0.5
        
        # Adjust for religious events
        ramadan_effect = 1.0 + (df["ramadan_flag"] * 0.1)
        expected = expected * ramadan_effect
        
        df["expected_usage"] = expected.clip(lower=0.01)
        
        return df
    
    def _create_deviation_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create usage deviation features."""
        print("Creating deviation features...")
        
        # Absolute deviation
        df["usage_deviation"] = df["usage_kwh"] - df["expected_usage"]
        
        # Percentage deviation
        df["percentage_deviation"] = ((df["usage_kwh"] - df["expected_usage"]) / 
                                      (df["expected_usage"] + 0.001)) * 100
        
        return df
    
    def _create_peer_comparison_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create features comparing consumer to peer groups."""
        print("Creating peer comparison features...")
        
        # Peer group: same area + same consumer type
        for (area, consumer_type), group_mask in df.groupby(["area_id", "consumer_type"]).groups.items():
            idx = list(group_mask)
            
            # Peer average usage
            peer_avg = df.loc[idx, "usage_kwh"].mean()
            df.loc[idx, "peer_group_avg_usage"] = peer_avg
            
            # Peer usage ratio
            df.loc[idx, "peer_usage_ratio"] = df.loc[idx, "usage_kwh"] / (peer_avg + 0.001)
        
        return df
    
    def _create_anomaly_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create binary anomaly indicator features."""
        print("Creating anomaly indicators...")
        
        # Abrupt drop: large negative change from previous hour
        for consumer_id in df["consumer_id"].unique():
            mask = df["consumer_id"] == consumer_id
            idx = df[mask].index
            
            usage_values = df.loc[idx, "usage_kwh"].values
            diffs = np.diff([0] + list(usage_values))
            pct_changes = diffs / (np.array([0.001] + list(usage_values[:-1])))
            
            # Flag if drop > 40% without external cause
            abrupt_drop = (pct_changes < -0.4).astype(int)
            df.loc[idx, "abrupt_drop_flag"] = abrupt_drop
        
        # Flatline usage: very low std over rolling window
        df["flatline_usage_flag"] = (
            (df["rolling_7_day_std_usage"] < 0.1) & 
            (df["usage_kwh"] > 0.01)
        ).astype(int)
        
        # Suspicious low usage in hot weather
        df["suspicious_low_usage_in_hot_weather_flag"] = (
            (df["temperature_c"] > 32) &
            (df["consumer_type"] == "residential") &
            (df["usage_kwh"] < df["expected_usage"] * 0.5)
        ).astype(int)
        
        return df
    
    def _encode_categoricals(self, df: pd.DataFrame) -> pd.DataFrame:
        """Encode categorical columns."""
        print("Encoding categorical features...")
        
        categorical_cols = ["consumer_type", "season", "religious_event_name"]
        
        for col in categorical_cols:
            if col in df.columns:
                if col not in self.categorical_encoders:
                    self.categorical_encoders[col] = LabelEncoder()
                    df[col] = self.categorical_encoders[col].fit_transform(df[col].astype(str))
                else:
                    df[col] = self.categorical_encoders[col].transform(df[col].astype(str))
        
        return df
    
    def get_feature_columns(self, df: pd.DataFrame) -> List[str]:
        """Get list of all feature columns (excluding id, label, and timestamp)."""
        exclude_cols = {"consumer_id", "timestamp", "theft_injected_flag", "label"}
        feature_cols = [col for col in df.columns if col not in exclude_cols]
        self.feature_columns = feature_cols
        return feature_cols


def process_raw_data(input_path: str = None, output_path: str = None) -> Tuple[pd.DataFrame, List[str]]:
    """Process raw data through feature engineering pipeline."""
    input_path = input_path or DEFAULT_CONFIG.mock_data_csv
    output_path = output_path or f"{DEFAULT_CONFIG.processed_data_dir}/processed_data.csv"
    
    # Load raw data
    print(f"Loading raw data from {input_path}...")
    df = pd.read_csv(input_path)
    print(f"Loaded {len(df)} records")
    
    # Engineer features
    engineer = FeatureEngineer()
    df = engineer.engineer_features(df)
    
    # Get feature columns
    feature_cols = engineer.get_feature_columns(df)
    
    # Save processed data
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"Processed data saved to {output_path}")
    
    # Save feature engineering metadata
    metadata = {
        "feature_columns": feature_cols,
        "categorical_encoders": {k: v.classes_.tolist() for k, v in engineer.categorical_encoders.items()},
    }
    
    metadata_path = f"{DEFAULT_CONFIG.preprocessors_dir}/feature_metadata.json"
    Path(metadata_path).parent.mkdir(parents=True, exist_ok=True)
    with open(metadata_path, "w") as f:
        json.dump(metadata, f, indent=2)
    
    print(f"Feature metadata saved to {metadata_path}")
    
    return df, feature_cols


if __name__ == "__main__":
    df, feature_cols = process_raw_data()
    print(f"\nProcessed data shape: {df.shape}")
    print(f"Feature count: {len(feature_cols)}")
    print(f"\nFirst few rows:")
    print(df.head())
