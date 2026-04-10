"""
Training pipeline that orchestrates all ML steps.
"""
import pandas as pd
import os
from pathlib import Path

from ml.data_generator import MockDataGenerator
from ml.feature_engineering import FeatureEngineer
from ml.models import SupervisedClassifier, AnomalyDetector
from ml.risk_scoring import RiskScorer
from app.core.config import (
    NUM_CONSUMERS,
    NUM_TRANSFORMERS,
    THEFT_RATIO,
    NOISE_LEVEL,
    MOCK_DATA_SEED,
)


def run_full_pipeline(
    num_consumers: int = NUM_CONSUMERS,
    num_transformers: int = NUM_TRANSFORMERS,
    days_of_data: int = 90,
    theft_ratio: float = THEFT_RATIO,
    noise_level: float = NOISE_LEVEL,
    random_seed: int = MOCK_DATA_SEED,
):
    """Run the complete ML pipeline from data generation to risk scoring."""

    print("=" * 80)
    print("PHASE 1: MOCK DATA GENERATION")
    print("=" * 80)

    # Generate mock data
    generator = MockDataGenerator(
        num_consumers=num_consumers,
        num_transformers=num_transformers,
        days_of_data=days_of_data,
        theft_ratio=theft_ratio,
        noise_level=noise_level,
        random_seed=random_seed,
    )

    consumers_df, readings_df, transformers_df = generator.generate_all_data()
    generator.save_to_csv(consumers_df, readings_df, transformers_df)

    print(f"✓ Generated {len(consumers_df)} consumers")
    print(f"✓ Generated {len(readings_df)} meter readings")
    print(f"✓ Generated {len(transformers_df)} transformer readings")
    print(f"✓ Theft cases: {consumers_df['is_theft'].sum()}")

    print("\n" + "=" * 80)
    print("PHASE 2: FEATURE ENGINEERING")
    print("=" * 80)

    # Feature engineering
    feature_engineer = FeatureEngineer(readings_df, consumers_df, transformers_df)
    features_df = feature_engineer.engineer_all_features()
    feature_engineer.add_trend_feature()
    features_df = feature_engineer.features
    feature_engineer.save_features()

    print(f"✓ Engineered {len(features_df.columns) - 4} features")
    print(f"✓ Features shape: {features_df.shape}")

    print("\n" + "=" * 80)
    print("PHASE 3: SUPERVISED CLASSIFIER")
    print("=" * 80)

    # Train classifier
    classifier = SupervisedClassifier(model_type="random_forest")
    classifier_metrics = classifier.train(features_df)
    classifier_predictions = classifier.predict(features_df)
    classifier.save()

    print("✓ Classifier trained and saved")
    print(f"  Feature importance (top 5):")
    for name, importance in classifier.get_feature_importance()[:5]:
        print(f"    {name}: {importance:.4f}")

    print("\n" + "=" * 80)
    print("PHASE 4: ANOMALY DETECTION")
    print("=" * 80)

    # Train anomaly detector
    anomaly_detector = AnomalyDetector(contamination=theft_ratio)
    anomaly_detector.train(features_df)
    anomaly_scores = anomaly_detector.predict_anomaly_score(features_df)
    anomaly_detector.save()

    print("✓ Anomaly detector trained and saved")

    print("\n" + "=" * 80)
    print("PHASE 5: RISK SCORING")
    print("=" * 80)

    # Generate risk scores
    risk_scorer = RiskScorer()
    risk_df = risk_scorer.score_consumers(features_df, classifier_predictions, anomaly_scores)
    risk_df = risk_scorer.adjust_rule_based_score(features_df, risk_df)

    # Merge with consumer info for context
    risk_df = risk_df.merge(
        features_df[["consumer_id", "consumer_type", "region_id"]], on="consumer_id"
    )

    # Save risk scores
    risk_output_path = Path("data/processed/risk_scores.csv")
    risk_output_path.parent.mkdir(parents=True, exist_ok=True)
    risk_df.to_csv(risk_output_path, index=False)

    print("✓ Risk scores calculated and saved")

    # Print statistics
    stats = RiskScorer.get_statistics(risk_df)
    print("\nRisk Summary:")
    print(f"  Total consumers: {stats['total_consumers']}")
    print(f"  High risk: {stats['high_risk_count']} ({stats['high_risk_count']/stats['total_consumers']*100:.1f}%)")
    print(f"  Medium risk: {stats['medium_risk_count']} ({stats['medium_risk_count']/stats['total_consumers']*100:.1f}%)")
    print(f"  Low risk: {stats['low_risk_count']} ({stats['low_risk_count']/stats['total_consumers']*100:.1f}%)")
    print(f"  Average risk score: {stats['average_risk_score']:.2f}")

    print("\n" + "=" * 80)
    print("PIPELINE COMPLETE")
    print("=" * 80)

    return consumers_df, readings_df, transformers_df, features_df, risk_df


if __name__ == "__main__":
    run_full_pipeline()
