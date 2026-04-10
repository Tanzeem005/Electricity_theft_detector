"""
Tests for risk scoring.
"""
import pytest
import pandas as pd
import numpy as np
from ml.risk_scoring import RiskScorer


def test_risk_scorer_score_calculation():
    """Test risk score calculation."""
    features_df = pd.DataFrame({
        "consumer_id": ["C00001", "C00002"],
        "tamper_flag_freq": [0, 5],
        "transformer_mismatch_contribution": [0.01, 0.15],
    })

    classifier_preds = np.array([0.3, 0.8])
    anomaly_scores = np.array([0.2, 0.9])

    scorer = RiskScorer()
    results = scorer.score_consumers(features_df, classifier_preds, anomaly_scores)

    assert len(results) == 2
    assert all(0 <= score <= 100 for score in results["final_risk_score"])
    assert all(cat in ["low", "medium", "high"] for cat in results["risk_category"])


def test_risk_category_assignment():
    """Test risk category assignment based on score."""
    scorer = RiskScorer()

    assert scorer._get_risk_category(20) == "low"
    assert scorer._get_risk_category(55) == "medium"
    assert scorer._get_risk_category(85) == "high"


def test_risk_statistics():
    """Test risk statistics calculation."""
    risk_df = pd.DataFrame({
        "consumer_id": [f"C{i:05d}" for i in range(100)],
        "final_risk_score": np.random.uniform(0, 100, 100),
        "risk_category": np.random.choice(["low", "medium", "high"], 100),
    })

    stats = RiskScorer.get_statistics(risk_df)

    assert stats["total_consumers"] == 100
    assert stats["high_risk_count"] >= 0
    assert stats["average_risk_score"] > 0
