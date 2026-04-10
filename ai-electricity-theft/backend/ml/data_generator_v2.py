"""
Mock data generator for electricity theft detection.
Generates realistic hourly consumption data with optional theft injections.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
import holidays
from ml.config import (
    DataGenerationConfig, 
    DatasetSize,
    ConsumerType,
    TheftSeverity,
    DEFAULT_CONFIG
)


class MockDataGenerator:
    """Generates realistic and synthetic electricity consumption data."""
    
    # Pakistan holidays and Islamic events
    PAKISTAN_HOLIDAYS = {
        "kashmir_day": (2, 5),
        "pakistan_day": (3, 23),
        "labour_day": (5, 1),
        "independence_day": (8, 14),
        "iqbal_day": (11, 9),
    }
    
    # Ramadan dates (approximate for 2024-2026)
    RAMADAN_PERIODS = [
        (datetime(2024, 3, 11), datetime(2024, 4, 11)),
        (datetime(2025, 2, 28), datetime(2025, 3, 30)),
        (datetime(2026, 2, 18), datetime(2026, 3, 20)),
    ]
    
    # Eid periods (Eid ul-Fitr and Eid ul-Adha)
    EID_PERIODS = [
        (datetime(2024, 4, 10), datetime(2024, 4, 12)),
        (datetime(2024, 6, 16), datetime(2024, 6, 18)),
        (datetime(2025, 3, 29), datetime(2025, 3, 31)),
        (datetime(2025, 6, 7), datetime(2025, 6, 9)),
    ]
    
    # Festival periods (approximate)
    FESTIVAL_PERIODS = [
        (datetime(2024, 1, 1), datetime(2024, 1, 3)),  # New Year
        (datetime(2024, 10, 1), datetime(2024, 10, 3)),  # Wedding season start
    ]
    
    def __init__(self, config: DataGenerationConfig = None):
        """Initialize the data generator with configuration."""
        self.config = config or DEFAULT_CONFIG.data_generation
        np.random.seed(self.config.random_seed)
        
    def generate(self) -> pd.DataFrame:
        """Generate the complete mock dataset."""
        print(f"Generating mock data with {self.config.num_consumers} consumers over {self.config.num_days} days...")
        
        # Create base timestamp range
        end_date = datetime(2024, 1, 1) + timedelta(days=self.config.num_days)
        date_range = pd.date_range(
            start=datetime(2024, 1, 1),
            end=end_date,
            freq='H'
        )
        
        # Generate consumer IDs
        consumer_ids = [f"C{i:04d}" for i in range(self.config.num_consumers)]
        
        # Generate area and transformer IDs
        areas = [f"A{i:02d}" for i in range(10)]
        transformers = [f"T{i:03d}" for i in range(30)]
        
        # Create consumer profiles
        consumer_profiles = self._create_consumer_profiles(consumer_ids, areas, transformers)
        
        # Generate all records
        all_records = []
        for consumer_id in consumer_ids:
            for timestamp in date_range:
                record = self._generate_record(consumer_id, timestamp, consumer_profiles)
                all_records.append(record)
        
        df = pd.DataFrame(all_records)
        print(f"Generated {len(df)} records")
        
        return df
    
    def _create_consumer_profiles(self, consumer_ids, areas, transformers):
        """Create consumer personality profiles for consistent behavior."""
        profiles = {}
        
        for consumer_id in consumer_ids:
            # Randomly assign consumer type based on distribution
            consumer_type = np.random.choice(
                list(self.config.consumer_type_distribution.keys()),
                p=list(self.config.consumer_type_distribution.values())
            )
            
            profiles[consumer_id] = {
                "consumer_type": consumer_type,
                "area_id": np.random.choice(areas),
                "transformer_id": np.random.choice(transformers),
                "base_usage_kwh": self._get_base_usage(consumer_type),
                "usage_volatility": np.random.uniform(0.1, 0.4),
                "is_theft_consumer": np.random.random() < self.config.theft_ratio,
                "theft_severity": np.random.choice(list(TheftSeverity)),
                "power_factor": np.random.uniform(0.85, 0.98),
                "voltage_base": np.random.uniform(215, 240),
                "peak_hour_adjustment": np.random.uniform(1.2, 1.8) if consumer_type != "industrial" else 1.1,
            }
        
        return profiles
    
    def _get_base_usage(self, consumer_type):
        """Get base usage for consumer type."""
        if consumer_type == "residential":
            return np.random.uniform(0.5, 2.0)  # kWh per hour
        elif consumer_type == "commercial":
            return np.random.uniform(2.0, 5.0)
        else:  # industrial
            return np.random.uniform(5.0, 15.0)
    
    def _generate_record(self, consumer_id, timestamp, consumer_profiles):
        """Generate a single hourly record."""
        profile = consumer_profiles[consumer_id]
        
        # Extract time features
        hour = timestamp.hour
        day_of_week = timestamp.dayofweek
        day_of_month = timestamp.day
        month = timestamp.month
        
        # Weather features
        temperature = self._generate_temperature(month)
        humidity = self._generate_humidity(temperature)
        
        # Time flags
        is_weekend = day_of_week >= 5
        is_peak_hour = hour in [8, 9, 10, 11, 12, 13, 18, 19, 20, 21]
        is_friday_prayer = day_of_week == 4 and hour in [12, 13]  # Friday prayer time
        
        # Load shedding (random, ~5% chance)
        has_load_shedding = np.random.random() < 0.05
        load_shedding_duration = np.random.randint(30, 180) if has_load_shedding else 0
        
        # Outage
        has_scheduled_outage = np.random.random() < 0.02
        
        # Religious/festival flags
        ramadan_flag = self._is_ramadan(timestamp)
        eid_period_flag = self._is_eid_period(timestamp)
        festival_period_flag = self._is_festival_period(timestamp)
        holiday_flag = self._is_holiday(timestamp)
        religious_event_flag = ramadan_flag or eid_period_flag
        
        # Calculate base usage
        base_usage = profile["base_usage_kwh"]
        
        # Apply consumer type effects
        if profile["consumer_type"] == "residential":
            # Residential peaks in evening and early morning
            if hour in [7, 8, 21, 22, 23, 0]:
                base_usage *= 1.5
            elif hour in [9, 10, 11, 12, 13, 14, 15, 16, 17]:
                base_usage *= 0.7
        elif profile["consumer_type"] == "commercial":
            # Commercial peaks during business hours
            if 8 <= hour <= 17:
                base_usage *= profile["peak_hour_adjustment"]
            elif is_peak_hour:
                base_usage *= 1.3
            else:
                base_usage *= 0.3
        # Industrial relatively stable
        
        # Temperature effect (higher temp = more cooling)
        temp_effect = 1.0 + (temperature - 25) * 0.05 if profile["consumer_type"] != "industrial" else 1.0
        
        # Load shedding effect
        outage_effect = 1.0 - (load_shedding_duration / 60.0) if has_load_shedding else 1.0
        
        # Religious event effect (Ramadan shifts usage, Friday prayer reduces some loads)
        religious_effect = 1.0
        if ramadan_flag:
            # In Ramadan, usage increases in evenings and decreases during day
            if 18 <= hour <= 23:
                religious_effect = 1.3
            elif 9 <= hour <= 16:
                religious_effect = 0.8
        
        if is_friday_prayer and profile["consumer_type"] in ["residential", "commercial"]:
            religious_effect *= 0.9
        
        # Festival effect
        festival_effect = 1.15 if festival_period_flag else 1.0
        
        # Calculate normal usage
        normal_usage = base_usage * temp_effect * outage_effect * religious_effect * festival_effect
        normal_usage += np.random.normal(0, normal_usage * profile["usage_volatility"])
        normal_usage = max(0.01, normal_usage)
        
        # Apply theft injection if this consumer has theft patterns
        actual_usage = normal_usage
        theft_injected = 0
        label = 0
        
        if profile["is_theft_consumer"] and not has_load_shedding and not has_scheduled_outage:
            actual_usage, theft_injected, label = self._inject_theft(
                normal_usage, 
                temperature,
                profile,
                hour,
                is_peak_hour,
                ramadan_flag
            )
        
        # Electrical parameters
        voltage = profile["voltage_base"] + np.random.normal(0, 2)
        current = (actual_usage * 1000) / (voltage * profile["power_factor"])
        
        # Grid estimates
        supply_demand_gap = np.random.uniform(-100, 100)
        transformer_supply = profile["base_usage_kwh"] * 30 * (1 + np.random.uniform(-0.2, 0.2))
        area_total_billed = base_usage * 25 * (1 + np.random.uniform(0, 0.15))
        
        # Season
        season = self._get_season(month)
        
        record = {
            # Identity and time
            "consumer_id": consumer_id,
            "timestamp": timestamp,
            "area_id": profile["area_id"],
            "transformer_id": profile["transformer_id"],
            "consumer_type": profile["consumer_type"],
            
            # Electricity and meter data
            "usage_kwh": actual_usage,
            "voltage": voltage,
            "current": current,
            "power_factor": profile["power_factor"],
            
            # Weather/context
            "temperature_c": temperature,
            "humidity_percent": humidity,
            "season": season,
            "month": month,
            "day_of_week": day_of_week,
            "hour_of_day": hour,
            "weekend_flag": int(is_weekend),
            "peak_hour_flag": int(is_peak_hour),
            
            # Grid/load shedding
            "load_shedding_flag": int(has_load_shedding),
            "load_shedding_duration_minutes": load_shedding_duration,
            "scheduled_outage_flag": int(has_scheduled_outage),
            "transformer_supply_estimate_kwh": transformer_supply,
            "area_total_billed_usage_kwh": area_total_billed,
            "supply_demand_gap_kwh": supply_demand_gap,
            
            # Religious/social/calendar
            "religious_event_flag": int(religious_event_flag),
            "religious_event_name": self._get_religious_event_name(timestamp),
            "holiday_flag": int(holiday_flag),
            "festival_period_flag": int(festival_period_flag),
            "ramadan_flag": int(ramadan_flag),
            "eid_period_flag": int(eid_period_flag),
            "friday_prayer_time_flag": int(is_friday_prayer),
            
            # Labels and metadata
            "theft_injected_flag": theft_injected,
            "label": label,
        }
        
        return record
    
    def _inject_theft(self, normal_usage, temperature, profile, hour, is_peak_hour, ramadan_flag):
        """Inject theft patterns into usage data."""
        severity = profile["theft_severity"]
        
        # Different theft patterns
        theft_type = np.random.choice([
            "suppressed_peak",
            "never_using_cooling",
            "flatline",
            "sudden_drop",
            "low_in_festival",
        ])
        
        actual_usage = normal_usage
        theft_flag = 0
        label = 0
        
        if theft_type == "suppressed_peak":
            # Lower than expected during peak hours or high temp
            if is_peak_hour or temperature > 32:
                if severity == TheftSeverity.LOW:
                    reduction = np.random.uniform(0.15, 0.25)
                elif severity == TheftSeverity.MEDIUM:
                    reduction = np.random.uniform(0.25, 0.45)
                else:  # HIGH
                    reduction = np.random.uniform(0.45, 0.65)
                actual_usage = normal_usage * (1 - reduction)
                theft_flag = 1
                label = 1
        
        elif theft_type == "never_using_cooling":
            # Suspiciously low usage in hot weather
            if temperature > 35 and profile["consumer_type"] == "residential":
                reduction = np.random.uniform(0.3, 0.6)
                actual_usage = normal_usage * (1 - reduction)
                theft_flag = 1
                label = 1
        
        elif theft_type == "flatline":
            # Consistent usage regardless of conditions
            if np.random.random() < 0.1:  # 10% of hours for this pattern
                # Keep usage constant at ~70% of normal
                actual_usage = normal_usage * 0.7
                theft_flag = 1
                label = 1
        
        elif theft_type == "sudden_drop":
            # Sudden drop without external cause
            if hour % 4 == 0 and np.random.random() < 0.15:
                reduction = np.random.uniform(0.4, 0.7)
                actual_usage = normal_usage * (1 - reduction)
                theft_flag = 1
                label = 1
        
        elif theft_type == "low_in_festival":
            # Unexpectedly low usage during festival/Ramadan
            if (ramadan_flag or np.random.random() < 0.05) and np.random.random() < 0.1:
                reduction = np.random.uniform(0.25, 0.45)
                actual_usage = normal_usage * (1 - reduction)
                theft_flag = 1
                label = 1
        
        actual_usage = max(0.01, actual_usage)
        return actual_usage, theft_flag, label
    
    def _generate_temperature(self, month):
        """Generate realistic temperature."""
        # Pakistan temperatures: hottest Apr-Jun, coolest Dec-Feb
        month_temps = {
            1: (12, 22),   # Jan
            2: (14, 25),   # Feb
            3: (18, 30),   # Mar
            4: (24, 36),   # Apr
            5: (28, 40),   # May
            6: (28, 38),   # Jun
            7: (26, 36),   # Jul
            8: (25, 35),   # Aug
            9: (22, 32),   # Sep
            10: (18, 28),  # Oct
            11: (14, 24),  # Nov
            12: (11, 20),  # Dec
        }
        
        min_temp, max_temp = month_temps.get(month, (15, 30))
        return np.random.uniform(min_temp, max_temp)
    
    def _generate_humidity(self, temperature):
        """Generate humidity correlated with temperature."""
        base_humidity = 65
        # Higher temp generally means lower humidity in Pakistan
        humidity = base_humidity - (temperature - 25) * 1.5
        humidity += np.random.normal(0, 10)
        return np.clip(humidity, 40, 95)
    
    def _get_season(self, month):
        """Get season from month."""
        if month in [12, 1, 2]:
            return "winter"
        elif month in [3, 4, 5]:
            return "spring"
        elif month in [6, 7, 8]:
            return "summer"
        else:
            return "autumn"
    
    def _is_ramadan(self, timestamp):
        """Check if date is during Ramadan."""
        for start, end in self.RAMADAN_PERIODS:
            if start <= timestamp <= end:
                return True
        return False
    
    def _is_eid_period(self, timestamp):
        """Check if date is during Eid."""
        for start, end in self.EID_PERIODS:
            if start <= timestamp <= end:
                return True
        return False
    
    def _is_festival_period(self, timestamp):
        """Check if date is during festival period."""
        for start, end in self.FESTIVAL_PERIODS:
            if start <= timestamp <= end:
                return True
        return False
    
    def _is_holiday(self, timestamp):
        """Check if date is a holiday."""
        for name, (month, day) in self.PAKISTAN_HOLIDAYS.items():
            if timestamp.month == month and timestamp.day == day:
                return True
        return False
    
    def _get_religious_event_name(self, timestamp):
        """Get the name of the religious event if any."""
        if self._is_ramadan(timestamp):
            return "ramadan"
        elif self._is_eid_period(timestamp):
            return "eid"
        elif timestamp.dayofweek == 4:  # Friday
            return "friday"
        return ""


def generate_and_save_mock_data(config: DataGenerationConfig = None, output_path: str = None):
    """Generate mock data and save to CSV."""
    config = config or DEFAULT_CONFIG.data_generation
    
    generator = MockDataGenerator(config)
    df = generator.generate()
    
    # Save to CSV
    if output_path is None:
        output_path = DEFAULT_CONFIG.mock_data_csv
    
    output_dir = Path(output_path).parent
    output_dir.mkdir(parents=True, exist_ok=True)
    
    df.to_csv(output_path, index=False)
    print(f"Mock data saved to {output_path}")
    print(f"  - Shape: {df.shape}")
    print(f"  - Columns: {list(df.columns)}")
    print(f"  - Theft ratio: {df['theft_injected_flag'].sum() / len(df):.2%}")
    print(f"  - Positive labels: {df['label'].sum() / len(df):.2%}")
    
    return df


if __name__ == "__main__":
    # Generate full prototype dataset
    config = DataGenerationConfig(dataset_size=DatasetSize.FULL_PROTOTYPE)
    df = generate_and_save_mock_data(config)
    print("\nDataset preview:")
    print(df.head())
