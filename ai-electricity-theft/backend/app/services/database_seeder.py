"""
Database seeder - loads mock data from CSV into database.
"""
import csv
from pathlib import Path
from sqlalchemy.orm import Session
from datetime import datetime
from app.models.database import Consumer, MeterReading, RiskAssessment


def seed_database_from_csv(db: Session, csv_path: str = "data/mock/mock_meter_data.csv"):
    """Load mock data from CSV into the database."""
    
    # Resolve path - try relative first, then absolute
    from pathlib import Path
    
    csv_file = Path(csv_path)
    if not csv_file.exists():
        # Try from backend directory
        csv_file = Path(__file__).parent.parent.parent / csv_path
    
    if not csv_file.exists():
        # Try absolute path from drive root
        csv_file = Path("d:\\Project_Electricity_Theft\\ai-electricity-theft") / csv_path
    
    print(f"Trying to load CSV from: {csv_file}")
    print(f"File exists: {csv_file.exists()}")
    
    if not csv_file.exists():
        print(f"CSV file not found at {csv_path} or {csv_file}")
        return {
            "status": "error",
            "message": f"CSV file not found"
        }
    
    try:
        # Read CSV
        print(f"Reading mock data from {csv_file}...")
        rows = []
        with open(csv_file, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                rows.append(row)
        
        print(f"✓ Loaded {len(rows)} records from CSV")
        
        if len(rows) == 0:
            return {
                "status": "error",
                "message": "CSV file is empty"
            }
        
        # Show sample row
        print(f"✓ Sample row: {rows[0]}")
        
        # Clear existing data
        print("Clearing existing data...")
        db.query(RiskAssessment).delete()
        db.query(MeterReading).delete()
        db.query(Consumer).delete()
        db.commit()
        print("✓ Data cleared")
        
        # Extract unique consumers (first occurrence)
        print("Extracting unique consumers...")
        seen_consumers = set()
        unique_consumers = []
        
        for row in rows:
            consumer_id = row['consumer_id']
            if consumer_id not in seen_consumers:
                unique_consumers.append(row)
                seen_consumers.add(consumer_id)
        
        print(f"✓ Found {len(unique_consumers)} unique consumers")
        
        consumer_count = 0
        theft_count = 0
        
        # Create consumer records
        print("Creating consumer records...")
        for row in unique_consumers:
            try:
                is_theft = int(row['label']) == 1
                
                # Debug first consumer
                if consumer_count == 0:
                    print(f"  First consumer: {row['consumer_id']}, type={row['consumer_type']}, theft={is_theft}")
                
                consumer = Consumer(
                    consumer_id=row['consumer_id'],
                    consumer_type=row['consumer_type'],
                    region_id=row['area_id'],
                    transformer_id=row['transformer_id'],
                    connected_load=float(row['usage_kwh']) * 2,
                    historical_avg_daily_usage=float(row['usage_kwh']) * 24,
                    is_theft=is_theft,
                )
                db.add(consumer)
                consumer_count += 1
                if is_theft:
                    theft_count += 1
            except Exception as e:
                print(f"✗ Error creating consumer {row.get('consumer_id')}: {e}")
                import traceback
                traceback.print_exc()
                continue
        
        db.commit()
        print(f"✓ Created {consumer_count} consumers ({theft_count} flagged as potential theft)")
        
        # Create meter reading records
        print("Creating meter readings...")
        reading_count = 0
        
        for idx, row in enumerate(rows):
            try:
                reading = MeterReading(
                    reading_id=f"{row['consumer_id']}_{row['timestamp']}",
                    consumer_id=row['consumer_id'],
                    timestamp=datetime.fromisoformat(row['timestamp']),
                    voltage=float(row['voltage']),
                    current=float(row['current']),
                    power_kwh=float(row['usage_kwh']),
                    power_factor=float(row['power_factor']),
                    meter_tamper_flag=int(row['label']) == 1,
                )
                db.add(reading)
                reading_count += 1
                
                # Batch commit every 100 records
                if reading_count % 100 == 0:
                    db.commit()
            except Exception as e:
                print(f"Error processing row {idx}: {e}")
                continue
        
        db.commit()
        print(f"Created {reading_count} meter readings")
        
        # Create initial risk assessments for each consumer
        print("Creating risk assessments...")
        risk_count = 0
        
        for consumer_row in unique_consumers:
            try:
                consumer_id = consumer_row['consumer_id']
                is_theft = int(consumer_row['label']) == 1
                
                # Calculate risk score based on theft flag and usage patterns
                if is_theft:
                    risk_score = 75.0 + float(consumer_row.get('theft_injected_flag', 0)) * 15
                    risk_category = "high"
                    probability = 0.85
                    reasoning = "Anomalous consumption pattern detected. Suspected meter tampering or illegal connection."
                else:
                    risk_score = 15.0 + (float(consumer_row.get('usage_kwh', 0)) * 5)
                    risk_category = "low"
                    probability = 0.15
                    reasoning = "Normal consumption pattern within expected baseline."
                
                # Clamp risk score
                risk_score = min(100.0, max(0.0, risk_score))
                
                risk_assessment = RiskAssessment(
                    consumer_id=consumer_id,
                    timestamp=datetime.utcnow(),
                    classifier_probability=probability,
                    anomaly_score=probability,
                    final_risk_score=risk_score,
                    risk_category=risk_category,
                    tamper_indicator=is_theft,
                    transformer_mismatch=5.0 if is_theft else 0.0,
                    reasoning=reasoning,
                )
                db.add(risk_assessment)
                risk_count += 1
            except Exception as e:
                print(f"Error creating risk assessment for {consumer_row.get('consumer_id')}: {e}")
                continue
        
        db.commit()
        print(f"Created {risk_count} risk assessments")
        
        return {
            "status": "success",
            "num_consumers": consumer_count,
            "num_readings": reading_count,
            "theft_cases": theft_count,
            "num_risk_assessments": risk_count,
            "message": f"Successfully seeded database with {consumer_count} consumers, {reading_count} readings and {risk_count} risk assessments"
        }
        
    except Exception as e:
        print(f"Error seeding database: {e}")
        db.rollback()
        import traceback
        traceback.print_exc()
        return {
            "status": "error",
            "message": str(e)
        }
