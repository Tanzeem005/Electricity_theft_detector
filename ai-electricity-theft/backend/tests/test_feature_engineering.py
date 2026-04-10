"""
Tests for feature engineering.
"""
import pytest
import pandas as pd
import numpy as np
from ml.data_generator import MockDataGenerator
from ml.feature_engineering import FeatureEngineer


def test_feature_engineering_output_shape():
    """Test feature engineering produces correct output shape."""
    generator = MockDataGenerator(
        num_consumers=50,
        days_of_data=7,
        random_seed=42,
    )
    consumers, readings, transformers = generator.generate_all_data()

    fe = FeatureEngineer(readings, consumers, transformers)
    features = fe.engineer_all_features()
    fe.add_trend_feature()
    features = fe.features

    assert len(features) == len(consumers)
    assert "consumer_id" in features.columns
    assert "is_theft" in features.columns


def test_feature_engineering_no_nan():
    """Test that engineered features don't have NaN values."""
    generator = MockDataGenerator(
        num_consumers=50,
        days_of_data=7,
        random_seed=42,
    )
    consumers, readings, transformers = generator.generate_all_data()

    fe = FeatureEngineer(readings, consumers, transformers)
    features = fe.engineer_all_features()
    fe.add_trend_feature()
    features = fe.features

    # Check for NaN in numeric columns
    numeric_cols = features.select_dtypes(include=[np.number]).columns
    for col in numeric_cols:
        assert not features[col].isna().any(), f"Column {col} has NaN values"


def test_feature_columns_list():
    """Test that feature columns list is returned correctly."""
    generator = MockDataGenerator(
        num_consumers=50,
        days_of_data=7,
        random_seed=42,
    )
    consumers, readings, transformers = generator.generate_all_data()

    fe = FeatureEngineer(readings, consumers, transformers)
    features = fe.engineer_all_features()
    fe.add_trend_feature()

    feature_cols = fe.get_feature_columns()

    assert len(feature_cols) > 0
    assert "consumer_id" not in feature_cols
    assert "is_theft" not in feature_cols
