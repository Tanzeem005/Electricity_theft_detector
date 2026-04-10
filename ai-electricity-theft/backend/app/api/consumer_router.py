"""
API router for consumer data endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from dotenv import load_dotenv

from app.db.database import get_db
from app.models.database import Consumer, MeterReading, RiskAssessment
from app.schemas.schemas import Consumer as ConsumerSchema, ConsumerDetail, ConsumerUsage

router = APIRouter(prefix="/api/consumers", tags=["consumers"])


@router.get("", response_model=List[ConsumerSchema])
def list_consumers(
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=1000),
):
    """List all consumers with pagination."""
    consumers = db.query(Consumer).offset(skip).limit(limit).all()
    return consumers


@router.get("/{consumer_id}", response_model=ConsumerDetail)
def get_consumer_detail(consumer_id: str, db: Session = Depends(get_db)):
    """Get detailed information about a specific consumer."""
    consumer = db.query(Consumer).filter(Consumer.consumer_id == consumer_id).first()

    if not consumer:
        raise HTTPException(status_code=404, detail="Consumer not found")

    # Get recent readings (last 7 days)
    from datetime import datetime, timedelta

    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    recent_readings = (
        db.query(MeterReading)
        .filter(
            MeterReading.consumer_id == consumer_id,
            MeterReading.timestamp >= seven_days_ago,
        )
        .order_by(MeterReading.timestamp.desc())
        .limit(168)  # 7 days * 24 hours
        .all()
    )

    readings_data = [
        ConsumerUsage(
            timestamp=reading.timestamp,
            power_kwh=reading.power_kwh,
            meter_tamper_flag=reading.meter_tamper_flag,
        )
        for reading in recent_readings
    ]

    # Get latest risk assessment
    latest_risk = (
        db.query(RiskAssessment)
        .filter(RiskAssessment.consumer_id == consumer_id)
        .order_by(RiskAssessment.timestamp.desc())
        .first()
    )

    return ConsumerDetail(
        id=consumer.id,
        consumer_id=consumer.consumer_id,
        consumer_type=consumer.consumer_type,
        region_id=consumer.region_id,
        transformer_id=consumer.transformer_id,
        connected_load=consumer.connected_load,
        historical_avg_daily_usage=consumer.historical_avg_daily_usage,
        is_theft=consumer.is_theft,
        created_at=consumer.created_at,
        recent_readings=readings_data,
        latest_risk_assessment=latest_risk,
    )


@router.get("/{consumer_id}/usage")
def get_consumer_usage(
    consumer_id: str,
    db: Session = Depends(get_db),
    days: int = Query(7, ge=1, le=90),
):
    """Get usage history for a consumer."""
    from datetime import datetime, timedelta

    start_date = datetime.utcnow() - timedelta(days=days)
    readings = (
        db.query(MeterReading)
        .filter(
            MeterReading.consumer_id == consumer_id,
            MeterReading.timestamp >= start_date,
        )
        .order_by(MeterReading.timestamp)
        .all()
    )

    if not readings:
        raise HTTPException(status_code=404, detail="No readings found for consumer")

    return {
        "consumer_id": consumer_id,
        "period_days": days,
        "reading_count": len(readings),
        "readings": [
            {
                "timestamp": reading.timestamp,
                "power_kwh": reading.power_kwh,
                "voltage": reading.voltage,
                "current": reading.current,
                "power_factor": reading.power_factor,
                "meter_tamper_flag": reading.meter_tamper_flag,
            }
            for reading in readings
        ],
    }
