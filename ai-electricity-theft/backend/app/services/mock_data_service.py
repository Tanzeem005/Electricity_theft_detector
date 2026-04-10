"""
Service layer for mock data generation and management.
"""
import pandas as pd
from sqlalchemy.orm import Session
from pathlib import Path
from datetime import datetime

from ml.data_generator_v2 import MockDataGenerator as MockDataGeneratorV2
from ml.config import DataGenerationConfig, DatasetSize
from app.models.database import Consumer, MeterReading, TransformerReading
from app.schemas.schemas import Consumer as ConsumerSchema


class MockDataService:
    """Service for generating and managing mock data."""

    def __init__(self):
        self.generation_status = "idle"
        self.last_error = None

    def generate_and_persist(
        self,
        db: Session,
        num_consumers: int = 300,
        num_transformers: int = 10,
        days_of_data: int = 90,
        theft_ratio: float = 0.12,
        noise_level: float = 0.05,
        random_seed: int = 42,
    ) -> dict:
        """Generate mock data using new generator and persist to database."""
        try:
            self.generation_status = "in_progress"
            
            print(f"Generating mock data: {num_consumers} consumers, {days_of_data} days...")
            
            # Use new data generator
            config = DataGenerationConfig(
                random_seed=random_seed,
                dataset_size=DatasetSize.FULL_PROTOTYPE,
            )
            # Override with request parameters
            config.size_presets["full_prototype"]["num_consumers"] = num_consumers
            config.size_presets["full_prototype"]["num_days"] = days_of_data
            config.theft_ratio = theft_ratio
            
            generator = MockDataGeneratorV2(config)
            df = generator.generate()
            
            print(f"Generated {len(df)} records")
            
            # Clear existing data
            print("Clearing existing data...")
            db.query(MeterReading).delete()
            db.query(Consumer).delete()
            db.commit()
            
            # Extract unique consumers and persist them
            print("Persisting consumers...")
            consumer_groups = df.groupby("consumer_id").agg({
                "consumer_type": "first",
                "area_id": "first",
                "transformer_id": "first",
                "usage_kwh": "mean",
                "label": "max",  # If any record is suspicious, mark consumer as theft
            }).reset_index()
            
            consumer_count = 0
            theft_count = 0
            
            for _, row in consumer_groups.iterrows():
                consumer = Consumer(
                    consumer_id=row["consumer_id"],
                    consumer_type=row["consumer_type"],
                    region_id=row["area_id"],
                    transformer_id=row["transformer_id"],
                    connected_load=row["usage_kwh"] * 2,
                    historical_avg_daily_usage=row["usage_kwh"] * 24,
                    is_theft=bool(row["label"]),
                )
                db.add(consumer)
                consumer_count += 1
                if row["label"]:
                    theft_count += 1
            
            db.commit()
            print(f"Persisted {consumer_count} consumers ({theft_count} flagged as theft)")
            
            # Persist meter readings
            print("Persisting meter readings...")
            reading_count = 0
            
            for idx, row in df.iterrows():
                reading = MeterReading(
                    reading_id=f"{row['consumer_id']}_{row['timestamp']}",
                    consumer_id=row["consumer_id"],
                    timestamp=pd.to_datetime(row["timestamp"]),
                    voltage=float(row["voltage"]),
                    current=float(row["current"]),
                    power_kwh=float(row["usage_kwh"]),
                    power_factor=float(row["power_factor"]),
                    meter_tamper_flag=bool(row["label"] == 1),
                )
                db.add(reading)
                reading_count += 1
                
                # Batch commit every 5000 records
                if reading_count % 5000 == 0:
                    db.commit()
                    print(f"  Committed {reading_count} readings...")
            
            db.commit()
            print(f"Persisted {reading_count} meter readings")
            
            # Save to CSV as well
            output_path = "data/mock/mock_meter_data.csv"
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            df.to_csv(output_path, index=False)
            print(f"Saved raw data to {output_path}")
            
            self.generation_status = "completed"
            
            return {
                "status": "success",
                "num_consumers": consumer_count,
                "num_readings": reading_count,
                "theft_cases": theft_count,
                "message": f"Generated {consumer_count} consumers with {reading_count} readings",
            }
        
        except Exception as e:
            self.generation_status = "failed"
            self.last_error = str(e)
            db.rollback()
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()
            return {
                "status": "error",
                "message": str(e),
            }


    def get_status(self) -> dict:
        """Get current generation status."""
        return {
            "status": self.generation_status,
            "last_error": self.last_error,
        }


