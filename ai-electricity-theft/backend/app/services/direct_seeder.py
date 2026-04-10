"""
Direct data seeder - bypasses CSV file, directly creates database records.
"""
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.models.database import Consumer, MeterReading, RiskAssessment


def seed_database_direct(db: Session) -> dict:
    """
    Create mock data directly without reading from CSV.
    This is a fallback when CSV loading fails.
    """
    
    try:
        print("Starting direct database seeding...")
        
        # Clear existing data
        print("Clearing existing data...")
        db.query(RiskAssessment).delete()
        db.query(MeterReading).delete()
        db.query(Consumer).delete()
        db.commit()
        print("✓ Cleared existing data")
        
        # Define mock consumers
        mock_consumers = [
            ("C0000", "residential", "A05", "T015", False),
            ("C0001", "commercial", "A03", "T008", False),
            ("C0002", "industrial", "A07", "T022", False),
            ("C0003", "residential", "A02", "T005", True),   # Theft
            ("C0004", "commercial", "A01", "T002", False),
            ("C0005", "residential", "A04", "T012", False),
            ("C0006", "residential", "A06", "T018", True),   # Theft
            ("C0007", "industrial", "A08", "T025", False),
            ("C0008", "commercial", "A09", "T028", False),
            ("C0009", "residential", "A00", "T001", True),   # Theft
            ("C0010", "residential", "A01", "T003", False),
            ("C0011", "commercial", "A05", "T016", False),
            ("C0012", "industrial", "A02", "T006", False),
            ("C0013", "residential", "A03", "T009", True),   # Theft
            ("C0014", "commercial", "A07", "T023", False),
            ("C0015", "residential", "A04", "T013", False),
            ("C0016", "residential", "A06", "T019", True),   # Theft
            ("C0017", "industrial", "A08", "T026", False),
            ("C0018", "commercial", "A09", "T029", False),
            ("C0019", "residential", "A00", "T000", False),
        ]
        
        # Create consumers
        print(f"Creating {len(mock_consumers)} consumers...")
        consumers = []
        theft_count = 0
        
        for consumer_id, consumer_type, area_id, transformer_id, is_theft in mock_consumers:
            consumer = Consumer(
                consumer_id=consumer_id,
                consumer_type=consumer_type,
                region_id=area_id,
                transformer_id=transformer_id,
                connected_load=5.0,
                historical_avg_daily_usage=50.0,
                is_theft=is_theft,
            )
            db.add(consumer)
            consumers.append(consumer)
            if is_theft:
                theft_count += 1
        
        db.commit()
        print(f"✓ Created {len(consumers)} consumers ({theft_count} flagged as theft)")
        
        # Create meter readings for each consumer
        print("Creating meter readings...")
        base_date = datetime(2024, 1, 1)
        reading_count = 0
        
        for consumer_id, consumer_type, _, _, is_theft in mock_consumers:
            # Create 10 hourly readings per consumer
            for hour in range(10):
                timestamp = base_date + timedelta(hours=hour)
                
                # Generate realistic usage based on type
                if consumer_type == "residential":
                    if is_theft:
                        usage = 0.5 if hour % 3 == 0 else 0.2  # Suspicious low usage
                    else:
                        usage = 1.5 if hour in [0, 7, 21] else 1.0  # Normal pattern
                elif consumer_type == "commercial":
                    if is_theft:
                        usage = 5.0 if hour % 4 == 0 else 3.0
                    else:
                        usage = 12.0 if 8 <= hour <= 17 else 5.0
                else:  # industrial
                    usage = 80.0 + (5.0 if not is_theft else -20.0)
                
                reading = MeterReading(
                    reading_id=f"{consumer_id}_{timestamp.isoformat()}",
                    consumer_id=consumer_id,
                    timestamp=timestamp,
                    voltage=228.0,
                    current=10.0,
                    power_kwh=usage,
                    power_factor=0.92,
                    meter_tamper_flag=is_theft,
                )
                db.add(reading)
                reading_count += 1
        
        db.commit()
        print(f"✓ Created {reading_count} meter readings")
        
        # Create risk assessments
        print("Creating risk assessments...")
        risk_count = 0
        
        for consumer_id, _, _, _, is_theft in mock_consumers:
            risk_score = 75.0 if is_theft else 15.0
            risk_category = "high" if is_theft else "low"
            probability = 0.85 if is_theft else 0.15
            reasoning = (
                "Anomalous consumption pattern detected. Suspected meter tampering."
                if is_theft
                else "Normal consumption pattern within expected baseline."
            )
            
            risk = RiskAssessment(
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
            db.add(risk)
            risk_count += 1
        
        db.commit()
        print(f"✓ Created {risk_count} risk assessments")
        
        return {
            "status": "success",
            "num_consumers": len(consumers),
            "num_readings": reading_count,
            "theft_cases": theft_count,
            "num_risk_assessments": risk_count,
            "message": f"✅ Successfully seeded database with {len(consumers)} consumers, {reading_count} readings, and {risk_count} risk assessments"
        }
        
    except Exception as e:
        print(f"❌ Error in direct seeding: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
        return {
            "status": "error",
            "message": str(e)
        }
