"""
Tests for mock data generation.
"""
import pytest
import pandas as pd
from ml.data_generator import MockDataGenerator


def test_mock_data_generator_consumers():
    """Test consumer generation."""
    generator = MockDataGenerator(
        num_consumers=100,
        random_seed=42,
    )
    consumers = generator.generate_consumers()

    assert len(consumers) == 100
    assert "consumer_id" in consumers.columns
    assert "consumer_type" in consumers.columns
    assert "is_theft" in consumers.columns
    assert consumers["is_theft"].sum() > 0


def test_mock_data_generator_readings():
    """Test meter reading generation."""
    generator = MockDataGenerator(
        num_consumers=50,
        days_of_data=7,
        random_seed=42,
    )
    consumers = generator.generate_consumers()
    readings = generator.generate_meter_readings(consumers)

    assert len(readings) > 0
    assert "reading_id" in readings.columns
    assert "consumer_id" in readings.columns
    assert "power_kwh" in readings.columns
    assert "timestamp" in readings.columns


def test_mock_data_generator_transformers():
    """Test transformer reading generation."""
    generator = MockDataGenerator(
        num_consumers=50,
        num_transformers=5,
        days_of_data=7,
        random_seed=42,
    )
    consumers = generator.generate_consumers()
    readings = generator.generate_meter_readings(consumers)
    transformers = generator.generate_transformer_readings(consumers, readings)

    assert len(transformers) > 0
    assert "transformer_id" in transformers.columns
    assert "total_output_kwh" in transformers.columns


def test_theft_ratio():
    """Test that theft ratio is respected."""
    generator = MockDataGenerator(
        num_consumers=100,
        theft_ratio=0.2,
        random_seed=42,
    )
    consumers = generator.generate_consumers()
    theft_count = consumers["is_theft"].sum()
    theft_ratio = theft_count / len(consumers)

    # Allow 5% deviation
    assert 0.15 <= theft_ratio <= 0.25
