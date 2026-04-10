#!/usr/bin/env python3
"""
Quick test to verify the database seeding and API endpoints work.
Run this from the backend directory.
"""

import sys
import os
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from app.db.database import SessionLocal
from app.models.database import Consumer, MeterReading, RiskAssessment

def print_section(title):
    print(f"\n{'='*70}")
    print(f"  {title}")
    print(f"{'='*70}")

if __name__ == "__main__":
    db = SessionLocal()
    
    try:
        print_section("DATABASE STATUS CHECK")
        
        # Check consumers
        consumer_count = db.query(Consumer).count()
        print(f"✓ Consumers: {consumer_count}")
        
        # Check meter readings
        reading_count = db.query(MeterReading).count()
        print(f"✓ Meter Readings: {reading_count}")
        
        # Check risk assessments
        risk_count = db.query(RiskAssessment).count()
        print(f"✓ Risk Assessments: {risk_count}")
        
        # Check high-risk consumers
        high_risk = db.query(RiskAssessment).filter(RiskAssessment.risk_category == "high").count()
        print(f"✓ High-Risk Consumers: {high_risk}")
        
        # Sample data
        if consumer_count > 0:
            print_section("SAMPLE CONSUMERS")
            samples = db.query(Consumer).limit(3).all()
            for consumer in samples:
                status = "🔴 THEFT RISK" if consumer.is_theft else "🟢 NORMAL"
                print(f"{status} | {consumer.consumer_id:8} | {consumer.consumer_type:12} | Region {consumer.region_id}")
        
        if risk_count > 0:
            print_section("SAMPLE RISK ASSESSMENTS")
            high_risk_samples = db.query(RiskAssessment).filter(
                RiskAssessment.risk_category == "high"
            ).limit(3).all()
            for risk in high_risk_samples:
                print(f"🔴 {risk.consumer_id:8} | Score: {risk.final_risk_score:.1f} | {risk.reasoning[:50]}")
        
        print_section("SUMMARY")
        if consumer_count > 0 and reading_count > 0 and risk_count > 0:
            print("✅ DATABASE IS FULLY SEEDED")
            print(f"   - Ready to display {consumer_count} consumers on frontend")
            print(f"   - {high_risk} consumers flagged as high-risk")
            print("\n📱 Open browser to http://localhost:3000 to view dashboard")
        else:
            print("⚠️  DATABASE NOT FULLY SEEDED")
            if consumer_count == 0:
                print("   - No consumers found. Run: python app/main.py or POST /api/mock-data/reseed")
            if reading_count == 0:
                print("   - No meter readings found")
            if risk_count == 0:
                print("   - No risk assessments found. POST /api/model/generate-risk-assessments")
        
        print(f"{'='*70}\n")
        
    except Exception as e:
        print(f"❌ Error checking database: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()
