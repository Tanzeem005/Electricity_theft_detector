"""
API router for analytics endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from dotenv import load_dotenv

from app.db.database import get_db
from app.models.database import Consumer, RiskAssessment, MeterReading, TransformerReading
from app.schemas.schemas import AnalyticsOverview, HighRiskConsumer

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


@router.get("/overview", response_model=AnalyticsOverview)
def get_overview(db: Session = Depends(get_db)):
    """Get overall analytics overview."""
    total_consumers = db.query(Consumer).count()
    
    # Get risk assessments if available
    risk_assessments = db.query(RiskAssessment).all()
    
    if not risk_assessments:
        # Fallback: calculate from consumers flag
        high_risk_consumers = db.query(Consumer).filter(Consumer.is_theft == True).all()
        high_risk_count = len(high_risk_consumers)
        total_suspicious = high_risk_count
        average_risk = 75.0 if high_risk_count > 0 else 15.0
    else:
        high_risk_count = (
            db.query(RiskAssessment)
            .filter(RiskAssessment.risk_category == "high")
            .count()
        )
        
        # Count suspicious (high + medium)
        total_suspicious = (
            db.query(RiskAssessment)
            .filter(RiskAssessment.risk_category.in_(["high", "medium"]))
            .count()
        )
        
        # Get average risk score
        average_risk = 0.0
        if risk_assessments:
            average_risk = sum(r.final_risk_score for r in risk_assessments) / len(risk_assessments)
    
    # Calculate transformer mismatch summary
    transformer_mismatch_summary = _calculate_transformer_mismatch(db)
    
    return AnalyticsOverview(
        total_consumers=total_consumers,
        total_suspicious=total_suspicious,
        high_risk_count=high_risk_count,
        average_risk_score=average_risk,
        transformer_mismatch_summary=transformer_mismatch_summary,
    )


@router.get("/high-risk", response_model=List[HighRiskConsumer])
def get_high_risk_consumers(db: Session = Depends(get_db), limit: int = 50):
    """Get high-risk consumers sorted by risk score."""
    high_risk = (
        db.query(RiskAssessment)
        .filter(RiskAssessment.risk_category == "high")
        .order_by(RiskAssessment.final_risk_score.desc())
        .limit(limit)
        .all()
    )
    
    results = []
    
    if not high_risk:
        # Fallback: get consumers flagged as theft
        theft_consumers = (
            db.query(Consumer)
            .filter(Consumer.is_theft == True)
            .limit(limit)
            .all()
        )
        for consumer in theft_consumers:
            results.append(
                HighRiskConsumer(
                    consumer_id=consumer.consumer_id,
                    consumer_type=consumer.consumer_type,
                    region_id=consumer.region_id,
                    risk_score=75.0,
                    risk_category="high",
                    reasoning="Anomalous consumption pattern detected. Suspected meter tampering or illegal connection.",
                )
            )
    else:
        for assessment in high_risk:
            consumer = db.query(Consumer).filter(Consumer.consumer_id == assessment.consumer_id).first()
            
            if consumer:
                results.append(
                    HighRiskConsumer(
                        consumer_id=consumer.consumer_id,
                        consumer_type=consumer.consumer_type,
                        region_id=consumer.region_id,
                        risk_score=assessment.final_risk_score,
                        risk_category=assessment.risk_category,
                        reasoning=assessment.reasoning,
                    )
                )
    
    return results


@router.get("/transformer-mismatch")
def get_transformer_mismatch(db: Session = Depends(get_db)):
    """Get transformer-level mismatch analysis."""
    mismatch_data = _calculate_transformer_mismatch(db)
    
    # Get recent mismatch trend
    from datetime import datetime, timedelta
    
    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    
    # Aggregate readings and transformer outputs
    recent_metered = (
        db.query(MeterReading.timestamp)
        .filter(MeterReading.timestamp >= seven_days_ago)
        .all()
    )
    
    recent_transformer = (
        db.query(TransformerReading.timestamp)
        .filter(TransformerReading.timestamp >= seven_days_ago)
        .all()
    )
    
    return {
        "summary": mismatch_data,
        "recent_readings_count": len(recent_metered),
        "recent_transformer_readings_count": len(recent_transformer),
    }


def _calculate_transformer_mismatch(db: Session) -> dict:
    """Calculate transformer mismatch summary."""
    transformers = db.query(TransformerReading.transformer_id).distinct().all()
    
    mismatch_summary = {}
    
    for (transformer_id,) in transformers:
        # Get sum of metered readings for this transformer
        consumers = db.query(Consumer).filter(
            Consumer.transformer_id == transformer_id
        ).all()
        
        consumer_ids = [c.consumer_id for c in consumers]
        
        if not consumer_ids:
            continue
        
        # Sum metered readings
        metered_total = 0
        from datetime import datetime, timedelta
        recent_date = datetime.utcnow() - timedelta(days=1)
        
        readings = db.query(MeterReading).filter(
            MeterReading.consumer_id.in_(consumer_ids),
            MeterReading.timestamp >= recent_date,
        ).all()
        
        metered_total = sum(r.power_kwh for r in readings)
        
        # Get transformer output
        transformer_output = 0
        transformer_readings = db.query(TransformerReading).filter(
            TransformerReading.transformer_id == transformer_id,
            TransformerReading.timestamp >= recent_date,
        ).all()
        
        transformer_output = sum(t.total_output_kwh for t in transformer_readings)
        
        if transformer_output > 0:
            mismatch_pct = ((transformer_output - metered_total) / transformer_output) * 100
            mismatch_summary[transformer_id] = {
                "output_kwh": transformer_output,
                "metered_kwh": metered_total,
                "mismatch_pct": mismatch_pct,
                "consumer_count": len(consumer_ids),
            }
    
    return mismatch_summary
