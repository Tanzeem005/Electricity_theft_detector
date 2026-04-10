"""
API router for model training and metrics endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from dotenv import load_dotenv

from app.db.database import get_db
from app.services.model_service import ModelTrainingService
from app.services.database_seeder import seed_database_from_csv

router = APIRouter(prefix="/api/model", tags=["model"])

model_service = ModelTrainingService()


@router.post("/generate-risk-assessments")
def generate_risk_assessments(db: Session = Depends(get_db)):
    """Generate risk assessments from existing consumer data."""
    from app.models.database import Consumer, RiskAssessment
    from datetime import datetime
    
    try:
        # Get all consumers
        consumers = db.query(Consumer).all()
        
        if not consumers:
            raise HTTPException(status_code=400, detail="No consumers found. Seed database first.")
        
        # Clear existing risk assessments
        db.query(RiskAssessment).delete()
        db.commit()
        
        # Create risk assessments for each consumer
        for consumer in consumers:
            if consumer.is_theft:
                risk_score = 75.0
                risk_category = "high"
                probability = 0.85
                reasoning = "Anomalous consumption pattern detected. Suspected meter tampering or illegal connection."
            else:
                risk_score = 15.0
                risk_category = "low"
                probability = 0.15
                reasoning = "Normal consumption pattern within expected baseline."
            
            risk_assessment = RiskAssessment(
                consumer_id=consumer.consumer_id,
                timestamp=datetime.utcnow(),
                classifier_probability=probability,
                anomaly_score=probability,
                final_risk_score=risk_score,
                risk_category=risk_category,
                tamper_indicator=consumer.is_theft,
                transformer_mismatch=5.0 if consumer.is_theft else 0.0,
                reasoning=reasoning,
            )
            db.add(risk_assessment)
        
        db.commit()
        
        return {
            "status": "success",
            "message": f"Generated risk assessments for {len(consumers)} consumers"
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/train")
def train_models(db: Session = Depends(get_db)):
    """Train ML models."""
    result = model_service.train_models(db)

    if result["status"] == "error":
        raise HTTPException(status_code=500, detail=result["message"])

    return result


@router.get("/status")
def get_training_status():
    """Get status of model training."""
    return model_service.get_status()


@router.get("/metrics")
def get_model_metrics(db: Session = Depends(get_db)):
    """Get latest model metrics."""
    metrics = model_service.get_metrics(db)

    if not metrics:
        raise HTTPException(status_code=404, detail="No model metrics found")

    return metrics


@router.get("/feature-importance")
def get_feature_importance():
    """Get feature importance from trained classifier."""
    try:
        from ml.models import SupervisedClassifier

        classifier = SupervisedClassifier.load()
        importance = classifier.get_feature_importance()

        if not importance:
            raise HTTPException(status_code=404, detail="Feature importance not available")

        return {"features": [{"name": name, "importance": score} for name, score in importance]}

    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Trained classifier not found")
