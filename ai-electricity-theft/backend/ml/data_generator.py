"""
Mock data generator for electricity theft detection system.
Incorporates context-aware features and realistic theft patterns.
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Tuple, List, Dict
import os
from pathlib import Path

from app.core.config import (
    NUM_CONSUMERS,
    CONSUMER_TYPES,
    REGIONS,
    RELIGIOUS_EVENTS,
    HOLIDAYS,
    THEFT_RATIO,
    NOISE_LEVEL,
    MOCK_DATA_SEED,
    NUM_TRANSFORMERS,
)


class MockDataGenerator:
    """Generates realistic mock electricity consumption data."""

    def __init__(
        self,
        num_consumers: int = NUM_CONSUMERS,
        num_transformers: int = NUM_TRANSFORMERS,
        days_of_data: int = 90,
        theft_ratio: float = THEFT_RATIO,
        noise_level: float = NOISE_LEVEL,
        random_seed: int = MOCK_DATA_SEED,
    ):
        self.num_consumers = num_consumers
        self.num_transformers = num_transformers
        self.days_of_data = days_of_data
        self.theft_ratio = theft_ratio
        self.noise_level = noise_level
        np.random.seed(random_seed)

    def generate_consumers(self) -> pd.DataFrame:
        """Generate consumer metadata."""
        consumer_ids = [f"C{i:05d}" for i in range(self.num_consumers)]
        consumer_types = np.random.choice(CONSUMER_TYPES, self.num_consumers)
        regions = np.random.choice(REGIONS, self.num_consumers)
        transformer_ids = [
            f"T{np.random.randint(1, self.num_transformers + 1):03d}"
            for _ in range(self.num_consumers)
        ]

        # Base connected load by consumer type (kW)
        connected_load = np.where(
            consumer_types == "residential",
            np.random.uniform(2, 5, self.num_consumers),
            np.where(
                consumer_types == "commercial",
                np.random.uniform(10, 50, self.num_consumers),
                np.random.uniform(100, 500, self.num_consumers),
            ),
        )

        # Historical average daily usage by type (kWh)
        historical_avg = np.where(
            consumer_types == "residential",
            np.random.uniform(10, 30, self.num_consumers),
            np.where(
                consumer_types == "commercial",
                np.random.uniform(50, 200, self.num_consumers),
                np.random.uniform(500, 2000, self.num_consumers),
            ),
        )

        # Assign theft labels
        theft_mask = np.random.binomial(1, self.theft_ratio, self.num_consumers).astype(bool)

        consumers_df = pd.DataFrame(
            {
                "consumer_id": consumer_ids,
                "consumer_type": consumer_types,
                "region_id": regions,
                "transformer_id": transformer_ids,
                "connected_load": connected_load,
                "historical_avg_daily_usage": historical_avg,
                "is_theft": theft_mask,
            }
        )

        return consumers_df

    def _get_temperature_profile(self, day_of_year: int) -> float:
        """Get temperature for a given day (simplified seasonal model)."""
        # Sinusoidal pattern: hotter in summer (day 180), cooler in winter
        base_temp = 20 + 15 * np.sin(2 * np.pi * day_of_year / 365)
        noise = np.random.normal(0, 2)
        return max(5, min(45, base_temp + noise))

    def _get_load_shedding_status(self, day_of_year: int, hour: int) -> bool:
        """Determine if load shedding is active (simplified model)."""
        # Load shedding more likely in certain hours and seasons
        season = (day_of_year % 365) // 90
        is_peak_hour = 6 <= hour <= 10 or 17 <= hour <= 21
        base_probability = 0.15 if season in [1, 2] else 0.05  # Higher in summer/autumn
        probability = base_probability if is_peak_hour else base_probability * 0.3
        return np.random.random() < probability

    def _get_religious_event_multiplier(self, day_of_year: int) -> float:
        """Get usage multiplier due to religious events."""
        multiplier = 1.0
        for event in RELIGIOUS_EVENTS:
            start, end = event["date_range"]
            if start <= day_of_year <= end:
                multiplier *= event["usage_multiplier"]
        return multiplier

    def _is_holiday(self, day_of_year: int) -> bool:
        """Check if the day is a holiday."""
        # Simplified: just check if day_of_year matches any holiday
        # In real scenario, would need proper date handling
        return day_of_year % 7 == 0  # Weekends as simplified holidays

    def _generate_hourly_usage(
        self, consumer_row: pd.Series, timestamp: datetime, temperature: float
    ) -> Tuple[float, bool, float, float]:
        """
        Generate realistic hourly usage for a consumer.
        Returns: (usage_kwh, tamper_flag, voltage, current)
        """
        hour = timestamp.hour
        day_of_week = timestamp.weekday()
        day_of_year = timestamp.timetuple().tm_yday

        # Base usage determined by consumer type
        consumer_type = consumer_row["consumer_type"]
        historical_avg = consumer_row["historical_avg_daily_usage"]

        if consumer_type == "residential":
            # Peak usage: morning (6-9am) and evening (18-22pm)
            if 6 <= hour <= 9 or 18 <= hour <= 22:
                hourly_fraction = 0.12
            elif 22 <= hour or hour <= 6:
                hourly_fraction = 0.04
            else:
                hourly_fraction = 0.08
        elif consumer_type == "commercial":
            # Peak during business hours (8am-6pm)
            if 8 <= hour <= 18 and day_of_week < 5:
                hourly_fraction = 0.10
            elif 8 <= hour <= 12 and day_of_week >= 5:
                hourly_fraction = 0.06
            else:
                hourly_fraction = 0.02
        else:  # industrial
            # More stable usage
            hourly_fraction = 0.10 if 6 <= hour <= 22 else 0.05

        # Apply context factors
        expected_usage = historical_avg * hourly_fraction

        # Temperature correlation: higher temp -> higher usage (AC)
        temp_multiplier = 1.0 + (temperature - 20) * 0.02  # 2% per degree above 20°C
        expected_usage *= temp_multiplier

        # Load shedding reduces usage
        load_shedding = self._get_load_shedding_status(day_of_year, hour)
        if load_shedding:
            expected_usage *= 0.5

        # Religious event/holiday adjustments
        event_mult = self._get_religious_event_multiplier(day_of_year)
        is_holiday = self._is_holiday(day_of_year)
        if is_holiday and consumer_type == "commercial":
            expected_usage *= 0.3
        else:
            expected_usage *= event_mult

        # Add noise
        noise = np.random.normal(1.0, self.noise_level)
        actual_usage = max(0, expected_usage * noise)

        # Theft patterns
        tamper_flag = False
        if consumer_row["is_theft"]:
            theft_pattern = np.random.choice(
                ["under_report", "flat_pattern", "temp_mismatch", "night_anomaly"]
            )
            if theft_pattern == "under_report":
                actual_usage *= np.random.uniform(0.3, 0.7)
            elif theft_pattern == "flat_pattern":
                actual_usage = historical_avg * hourly_fraction * 0.4 + np.random.normal(0, 0.5)
            elif theft_pattern == "temp_mismatch":
                # Low usage despite high temperature
                if temperature > 30:
                    actual_usage *= np.random.uniform(0.2, 0.5)
            elif theft_pattern == "night_anomaly":
                # Unusual night-time usage
                if 0 <= hour <= 6:
                    actual_usage *= np.random.uniform(0.8, 1.5)

            tamper_flag = np.random.random() < 0.1  # 10% chance of tampering flag

        actual_usage = max(0, actual_usage)

        # Voltage and Current (derived)
        voltage = np.random.uniform(218, 242) if not tamper_flag else np.random.uniform(180, 250)
        power_factor = 0.95 + np.random.normal(0, 0.02)
        current = (actual_usage * 1000) / (voltage * power_factor) if voltage * power_factor > 0 else 0

        return actual_usage, tamper_flag, voltage, current

    def generate_meter_readings(self, consumers_df: pd.DataFrame) -> pd.DataFrame:
        """Generate meter readings for all consumers."""
        readings = []
        start_date = datetime.now() - timedelta(days=self.days_of_data)

        reading_id = 0
        for day_offset in range(self.days_of_data):
            current_date = start_date + timedelta(days=day_offset)
            day_of_year = current_date.timetuple().tm_yday
            temperature = self._get_temperature_profile(day_of_year)

            for _, consumer_row in consumers_df.iterrows():
                for hour in range(24):
                    timestamp = current_date.replace(hour=hour)
                    usage, tamper_flag, voltage, current = self._generate_hourly_usage(
                        consumer_row, timestamp, temperature
                    )

                    readings.append(
                        {
                            "reading_id": f"R{reading_id:08d}",
                            "consumer_id": consumer_row["consumer_id"],
                            "timestamp": timestamp,
                            "voltage": voltage,
                            "current": current,
                            "power_kwh": usage,
                            "power_factor": voltage * current / (usage * 1000 + 1e-6),
                            "meter_tamper_flag": tamper_flag,
                        }
                    )
                    reading_id += 1

        return pd.DataFrame(readings)

    def generate_transformer_readings(self, consumers_df: pd.DataFrame, readings_df: pd.DataFrame) -> pd.DataFrame:
        """Generate transformer-level readings (sum of consumer readings)."""
        transformer_readings = []
        reading_id = 0

        # Group consumers by transformer
        transformers = consumers_df.groupby("transformer_id")

        # Get unique timestamps from meter readings
        unique_timestamps = readings_df["timestamp"].unique()

        for transformer_id in transformers.groups.keys():
            transformer_consumers = consumers_df[consumers_df["transformer_id"] == transformer_id][
                "consumer_id"
            ].tolist()
            transformer_readings_data = readings_df[
                readings_df["consumer_id"].isin(transformer_consumers)
            ]

            for timestamp in unique_timestamps:
                daily_readings = transformer_readings_data[
                    transformer_readings_data["timestamp"] == timestamp
                ]
                total_output = daily_readings["power_kwh"].sum()

                transformer_readings.append(
                    {
                        "transformer_id": transformer_id,
                        "timestamp": timestamp,
                        "total_output_kwh": total_output,
                    }
                )
                reading_id += 1

        return pd.DataFrame(transformer_readings)

    def generate_all_data(self) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """Generate all mock data."""
        print("Generating consumers...")
        consumers_df = self.generate_consumers()

        print("Generating meter readings...")
        readings_df = self.generate_meter_readings(consumers_df)

        print("Generating transformer readings...")
        transformer_df = self.generate_transformer_readings(consumers_df, readings_df)

        return consumers_df, readings_df, transformer_df

    def save_to_csv(self, consumers_df: pd.DataFrame, readings_df: pd.DataFrame, transformer_df: pd.DataFrame):
        """Save generated data to CSV files."""
        output_dir = Path("data/raw")
        output_dir.mkdir(parents=True, exist_ok=True)

        consumers_path = output_dir / "consumers.csv"
        readings_path = output_dir / "meter_readings.csv"
        transformer_path = output_dir / "transformer_readings.csv"

        consumers_df.to_csv(consumers_path, index=False)
        readings_df.to_csv(readings_path, index=False)
        transformer_df.to_csv(transformer_path, index=False)

        print(f"Saved consumers to {consumers_path}")
        print(f"Saved meter readings to {readings_path}")
        print(f"Saved transformer readings to {transformer_path}")

        return consumers_path, readings_path, transformer_path
