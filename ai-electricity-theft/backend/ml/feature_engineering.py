"""
Feature engineering pipeline for electricity theft detection.
Converts raw time-series readings into consumer-level ML features.
"""
import pandas as pd
import numpy as np
from typing import Tuple, Dict
from pathlib import Path


class FeatureEngineer:
    """Creates features from raw meter and transformer readings."""

    def __init__(self, readings_df: pd.DataFrame, consumers_df: pd.DataFrame, transformers_df: pd.DataFrame):
        self.readings_df = readings_df.copy()
        self.consumers_df = consumers_df.copy()
        self.transformers_df = transformers_df.copy()
        self.features = None

    def engineer_all_features(self) -> pd.DataFrame:
        """Create all features for machine learning."""
        self.features = pd.DataFrame()
        self.features["consumer_id"] = self.consumers_df["consumer_id"]
        self.features["consumer_type"] = self.consumers_df["consumer_type"]
        self.features["region_id"] = self.consumers_df["region_id"]
        self.features["is_theft"] = self.consumers_df["is_theft"]

        # Time-series aggregation features
        self._add_usage_statistics()
        self._add_temporal_features()
        self._add_tamper_features()
        self._add_peer_comparison_features()
        self._add_historical_deviation()
        self._add_transformer_features()
        self._add_peak_statistics()
        self._add_temp_usage_correlation()

        return self.features

    def _add_usage_statistics(self):
        """Add basic usage statistics."""
        consumer_usage = self.readings_df.groupby("consumer_id")["power_kwh"].agg(
            [
                ("avg_daily_usage", "mean"),
                ("std_daily_usage", "std"),
                ("min_usage", "min"),
                ("max_usage", "max"),
            ]
        ).reset_index()

        # Fill NaN std with 0
        consumer_usage["std_daily_usage"].fillna(0, inplace=True)

        self.features = self.features.merge(consumer_usage, on="consumer_id", how="left")

    def _add_temporal_features(self):
        """Add features based on time-of-day patterns."""
        self.readings_df["hour"] = pd.to_datetime(self.readings_df["timestamp"]).dt.hour

        # Calculate night (0-6am) vs day (6pm-11pm) usage ratio
        night_usage = self.readings_df[self.readings_df["hour"].isin(range(0, 7))].groupby(
            "consumer_id"
        )["power_kwh"].sum()
        day_usage = self.readings_df[self.readings_df["hour"].isin(range(18, 23))].groupby(
            "consumer_id"
        )["power_kwh"].sum()

        temporal_features = pd.DataFrame(
            {
                "consumer_id": night_usage.index,
                "night_day_ratio": night_usage.values / (day_usage.reindex(night_usage.index).values + 1e-6),
            }
        )

        self.features = self.features.merge(temporal_features, on="consumer_id", how="left")

    def _add_tamper_features(self):
        """Add features related to meter tampering."""
        tamper_stats = self.readings_df.groupby("consumer_id")["meter_tamper_flag"].agg(
            [
                ("tamper_flag_freq", "sum"),
                ("tamper_flag_ratio", "mean"),
            ]
        ).reset_index()

        self.features = self.features.merge(tamper_stats, on="consumer_id", how="left")

    def _add_peer_comparison_features(self):
        """Compare consumer usage to peer groups."""
        # Group by consumer type and region
        peer_stats = self.readings_df.merge(
            self.consumers_df[["consumer_id", "consumer_type", "region_id"]], on="consumer_id"
        )
        peer_stats = peer_stats.groupby(["consumer_type", "region_id"])["power_kwh"].mean()

        # Calculate deviation from peer average
        peer_deviations = []
        for _, consumer_row in self.consumers_df.iterrows():
            consumer_id = consumer_row["consumer_id"]
            consumer_type = consumer_row["consumer_type"]
            region_id = consumer_row["region_id"]

            consumer_avg = self.readings_df[self.readings_df["consumer_id"] == consumer_id][
                "power_kwh"
            ].mean()

            try:
                peer_avg = peer_stats[(consumer_type, region_id)]
                deviation = (consumer_avg - peer_avg) / (peer_avg + 1e-6)
            except KeyError:
                deviation = 0

            peer_deviations.append({"consumer_id": consumer_id, "peer_deviation": deviation})

        peer_df = pd.DataFrame(peer_deviations)
        self.features = self.features.merge(peer_df, on="consumer_id", how="left")

    def _add_historical_deviation(self):
        """Compare actual usage to stated historical average."""
        consumer_actuals = self.readings_df.groupby("consumer_id")["power_kwh"].mean().reset_index()
        consumer_actuals.columns = ["consumer_id", "actual_avg"]

        merged = consumer_actuals.merge(
            self.consumers_df[["consumer_id", "historical_avg_daily_usage"]], on="consumer_id"
        )
        merged["historical_deviation"] = (
            (merged["actual_avg"] - merged["historical_avg_daily_usage"])
            / (merged["historical_avg_daily_usage"] + 1e-6)
        )

        self.features = self.features.merge(
            merged[["consumer_id", "historical_deviation"]], on="consumer_id", how="left"
        )

    def _add_transformer_features(self):
        """Calculate transformer-level mismatch contribution."""
        # Sum total metered readings per transformer per hour
        transformer_metered = self.readings_df.merge(
            self.consumers_df[["consumer_id", "transformer_id"]], on="consumer_id"
        )
        transformer_metered = transformer_metered.groupby(
            ["transformer_id", "timestamp"]
        )["power_kwh"].sum().reset_index()
        transformer_metered.columns = ["transformer_id", "timestamp", "metered_total"]

        # Merge with actual transformer readings
        merged_transformer = transformer_metered.merge(
            self.transformers_df, on=["transformer_id", "timestamp"], how="left"
        )
        merged_transformer["mismatch"] = (
            (merged_transformer["total_output_kwh"] - merged_transformer["metered_total"])
            / (merged_transformer["total_output_kwh"] + 1e-6)
        )

        # Attribution: distribute mismatch across consumers connected to that transformer
        mismatch_by_transformer = (
            merged_transformer.groupby("transformer_id")["mismatch"].mean().reset_index()
        )

        consumer_transformer_map = (
            self.consumers_df[["consumer_id", "transformer_id"]].drop_duplicates()
        )

        mismatch_contribution = consumer_transformer_map.merge(
            mismatch_by_transformer, on="transformer_id"
        )
        mismatch_contribution.columns = ["consumer_id", "transformer_id", "transformer_mismatch_contribution"]

        self.features = self.features.merge(
            mismatch_contribution[["consumer_id", "transformer_mismatch_contribution"]],
            on="consumer_id",
            how="left",
        )

    def _add_peak_statistics(self):
        """Add peak hour usage statistics."""
        readings_with_hour = self.readings_df.copy()
        readings_with_hour["hour"] = pd.to_datetime(readings_with_hour["timestamp"]).dt.hour

        peak_stats = []
        for consumer_id in self.consumers_df["consumer_id"]:
            consumer_readings = readings_with_hour[readings_with_hour["consumer_id"] == consumer_id]

            if len(consumer_readings) == 0:
                peak_stats.append({"consumer_id": consumer_id, "peak_hour_variance": 0})
                continue

            hourly_usage = consumer_readings.groupby("hour")["power_kwh"].mean()
            peak_hour_variance = hourly_usage.std()

            peak_stats.append({"consumer_id": consumer_id, "peak_hour_variance": peak_hour_variance})

        peak_df = pd.DataFrame(peak_stats)
        self.features = self.features.merge(peak_df, on="consumer_id", how="left")

    def _add_temp_usage_correlation(self):
        """Add feature for temperature-usage mismatch (potential theft indicator)."""
        # Simplified: use a proxy based on hour patterns
        # In real scenario, would correlate with actual temperature data

        readings_with_hour = self.readings_df.copy()
        readings_with_hour["hour"] = pd.to_datetime(readings_with_hour["timestamp"]).dt.hour

        temp_mismatch = []
        for consumer_id in self.consumers_df["consumer_id"]:
            consumer_readings = readings_with_hour[readings_with_hour["consumer_id"] == consumer_id]

            if len(consumer_readings) == 0:
                temp_mismatch.append({"consumer_id": consumer_id, "low_temp_high_usage": 0})
                continue

            # Treat hour 12-14 as "hot period" (arbitrary proxy)
            hot_period_usage = consumer_readings[consumer_readings["hour"].isin(range(12, 15))][
                "power_kwh"
            ].mean()
            cold_period_usage = consumer_readings[consumer_readings["hour"].isin(range(2, 5))][
                "power_kwh"
            ].mean()

            # If cold period usage is high relative to hot, suspicious
            ratio = (cold_period_usage / (hot_period_usage + 1e-6)) if hot_period_usage > 0 else 0

            temp_mismatch.append(
                {
                    "consumer_id": consumer_id,
                    "low_temp_high_usage": max(0, min(1, ratio - 1.0)),
                }
            )

        temp_df = pd.DataFrame(temp_mismatch)
        self.features = self.features.merge(temp_df, on="consumer_id", how="left")

    def add_trend_feature(self):
        """Add usage trend (slope over time)."""
        trends = []
        for consumer_id in self.consumers_df["consumer_id"]:
            consumer_readings = self.readings_df[self.readings_df["consumer_id"] == consumer_id].copy()

            if len(consumer_readings) < 2:
                trends.append({"consumer_id": consumer_id, "usage_trend": 0})
                continue

            # Convert timestamp to numeric
            consumer_readings["timestamp_numeric"] = pd.to_datetime(
                consumer_readings["timestamp"]
            ).astype(int) / 10 ** 9

            # Simple linear regression slope
            x = consumer_readings["timestamp_numeric"].values
            y = consumer_readings["power_kwh"].values

            slope = np.polyfit(x, y, 1)[0]
            trends.append({"consumer_id": consumer_id, "usage_trend": slope})

        trends_df = pd.DataFrame(trends)
        self.features = self.features.merge(trends_df, on="consumer_id", how="left")

        return self.features

    def get_feature_columns(self) -> list:
        """Get list of ML feature columns."""
        exclude_cols = ["consumer_id", "consumer_type", "region_id", "is_theft"]
        return [col for col in self.features.columns if col not in exclude_cols]

    def save_features(self, output_path: str = "data/processed/features.csv"):
        """Save engineered features to CSV."""
        output_dir = Path(output_path).parent
        output_dir.mkdir(parents=True, exist_ok=True)

        self.features.to_csv(output_path, index=False)
        print(f"Saved features to {output_path}")

        return output_path
