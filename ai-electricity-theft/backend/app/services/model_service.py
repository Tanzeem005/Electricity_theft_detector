"""
Service layer for model training and predictions.
"""
import pandas as pd
import os
from pathlib import Path
from sqlalchemy.orm import Session
from datetime import datetime, timedelta

from ml.feature_engineering import FeatureEngineer
from ml.models import SupervisedClassifier, AnomalyDetector
from ml.risk_scoring import RiskScorer
from app.models.database import (
    Consumer,
    MeterReading,
    TransformerReading,
    ModelMetadata,
    RiskAssessment,
)
from app.schemas.schemas import ModelMetricsResponse


class ModelTrainingService:
    """Service for training ML models."""

    def __init__(self):
        self.training_status = "idle"
        self.last_error = None
        self.latest_metrics = None

    def train_models(self, db: Session) -> dict:
        """Train classifier and anomaly detector."""
        try:
            self.training_status = "in_progress"

            # Load data from database
            print("Loading data from database...")
            consumers_df = self._load_consumers(db)
            readings_df = self._load_readings(db)
            transformers_df = self._load_transformers(db)

            # Feature engineering
            print("Engineering features...")
            feature_engineer = FeatureEngineer(readings_df, consumers_df, transformers_df)
            features_df = feature_engineer.engineer_all_features()
            feature_engineer.add_trend_feature()
            features_df = feature_engineer.features

            # Train classifier
            print("Training classifier...")
            classifier = SupervisedClassifier(model_type="random_forest")
            classifier_metrics = classifier.train(features_df)
            classifier_predictions = classifier.predict(features_df)
            classifier.save()

            # Train anomaly detector
            print("Training anomaly detector...")
            anomaly_detector = AnomalyDetector(contamination=0.15)
            anomaly_detector.train(features_df)
            anomaly_scores = anomaly_detector.predict_anomaly_score(features_df)
            anomaly_detector.save()

            # Generate risk scores
            print("Generating risk scores...")
            risk_scorer = RiskScorer()
            risk_df = risk_scorer.score_consumers(
                features_df, classifier_predictions, anomaly_scores
            )
            risk_df = risk_scorer.adjust_rule_based_score(features_df, risk_df)

            # Save results
            self._save_risk_assessments(db, risk_df)

            # Save model metadata
            self._save_model_metadata(db, classifier_metrics)

            self.latest_metrics = classifier_metrics
            self.training_status = "completed"

            stats = RiskScorer.get_statistics(risk_df)

            return {
                "status": "success",
                "metrics": classifier_metrics,
                "risk_summary": stats,
            }

        except Exception as e:
            self.training_status = "failed"
            self.last_error = str(e)
            print(f"Training error: {e}")
            return {
                "status": "error",
                "message": str(e),
            }

    def _load_consumers(self, db: Session) -> pd.DataFrame:
        """Load consumers from database."""
        consumers = db.query(Consumer).all()
        data = []
        for consumer in consumers:
            data.append(
                {
                    "consumer_id": consumer.consumer_id,
                    "consumer_type": consumer.consumer_type,
                    "region_id": consumer.region_id,
                    "transformer_id": consumer.transformer_id,
                    "connected_load": consumer.connected_load,
                    "historical_avg_daily_usage": consumer.historical_avg_daily_usage,
                    "is_theft": consumer.is_theft,
                }
            )
        return pd.DataFrame(data)

    def _load_readings(self, db: Session) -> pd.DataFrame:
        """Load meter readings from database."""
        readings = db.query(MeterReading).all()
        data = []
        for reading in readings:
            data.append(
                {
                    "reading_id": reading.reading_id,
                    "consumer_id": reading.consumer_id,
                    "timestamp": reading.timestamp,
                    "voltage": reading.voltage,
                    "current": reading.current,
                    "power_kwh": reading.power_kwh,
                    "power_factor": reading.power_factor,
                    "meter_tamper_flag": reading.meter_tamper_flag,
                }
            )
        return pd.DataFrame(data)

    def _load_transformers(self, db: Session) -> pd.DataFrame:
        """Load transformer readings from database."""
        transformers = db.query(TransformerReading).all()
        data = []
        for transformer in transformers:
            data.append(
                {
                    "transformer_id": transformer.transformer_id,
                    "timestamp": transformer.timestamp,
                    "total_output_kwh": transformer.total_output_kwh,
                }
            )
        return pd.DataFrame(data)

    def _save_risk_assessments(self, db: Session, risk_df: pd.DataFrame):
        """Save risk assessments to database."""
        db.query(RiskAssessment).delete()

        for _, row in risk_df.iterrows():
            assessment = RiskAssessment(
                consumer_id=row["consumer_id"],
                classifier_probability=row["classifier_probability"],
                anomaly_score=row["anomaly_score"],
                final_risk_score=row["final_risk_score"],
                risk_category=row["risk_category"],
                tamper_indicator=row["tamper_indicator"],
                transformer_mismatch=row["transformer_mismatch"],
                reasoning=row["reasoning"],
            )
            db.add(assessment)

        db.commit()

    def _save_model_metadata(self, db: Session, metrics: dict):
        """Save model metadata to database."""
        metadata = ModelMetadata(
            model_type="classifier",
            model_version="v1",
            accuracy=metrics.get("accuracy", 0),
            precision=metrics.get("precision", 0),
            recall=metrics.get("recall", 0),
            f1_score=metrics.get("f1_score", 0),
        )
        db.add(metadata)
        db.commit()

    def get_status(self) -> dict:
        """Get current training status."""
        return {
            "status": self.training_status,
            "last_error": self.last_error,
            "metrics": self.latest_metrics,
        }

    def get_metrics(self, db: Session) -> ModelMetricsResponse:
        """Get latest model metrics."""
        metadata = db.query(ModelMetadata).order_by(ModelMetadata.trained_at.desc()).first()

        if not metadata:
            return None

        return ModelMetricsResponse(
            model_type=metadata.model_type,
            model_version=metadata.model_version,
            accuracy=metadata.accuracy,
            precision=metadata.precision,
            recall=metadata.recall,
            f1_score=metadata.f1_score,
            trained_at=metadata.trained_at,
        )
