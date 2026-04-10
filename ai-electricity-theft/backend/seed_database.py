#!/usr/bin/env python3
"""
Quick script to seed the database with mock data from CSV.
Run this from the backend directory: python seed_database.py
"""

import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from app.db.database import SessionLocal
from app.services.database_seeder import seed_database_from_csv

if __name__ == "__main__":
    print("\n" + "="*70)
    print("ELECTRICITY THEFT DETECTION - DATABASE SEEDER")
    print("="*70)
    
    db = SessionLocal()
    try:
        result = seed_database_from_csv(db, csv_path="data/mock/mock_meter_data.csv")
        print(f"\n✓ Status: {result['status']}")
        print(f"✓ Message: {result['message']}")
        
        if result['status'] == 'success':
            print(f"\n✓ Consumers created: {result['num_consumers']}")
            print(f"✓ Meter readings created: {result['num_readings']}")
            print(f"✓ Theft cases flagged: {result['theft_cases']}")
            print(f"\nDatabase is now ready! Go to http://localhost:3000 to view the data.")
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()
    
    print("="*70 + "\n")
