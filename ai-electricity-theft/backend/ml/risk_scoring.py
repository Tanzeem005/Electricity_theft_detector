"""
Risk scoring logic combining multiple detection methods.
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
from app.core.config import RISK_SCORE_THRESHOLDS


class RiskScorer:
    """Combines multiple signals into a final risk score."""

    def __init__(
        self,
        classifier_weight: float = 0.4,
        anomaly_weight: float = 0.3,
        tamper_weight: float = 0.15,
        transformer_mismatch_weight: float = 0.15,
    ):
        self.classifier_weight = classifier_weight
        self.anomaly_weight = anomaly_weight
        self.tamper_weight = tamper_weight
        self.transformer_mismatch_weight = transformer_mismatch_weight

    def score_consumers(
        self,
        features_df: pd.DataFrame,
        classifier_predictions: np.ndarray,
        anomaly_scores: np.ndarray,
    ) -> pd.DataFrame:
        """
        Calculate risk scores for all consumers.
        
        Args:
            features_df: DataFrame with consumer features
            classifier_predictions: Array of theft probabilities (0-1) from classifier
            anomaly_scores: Array of anomaly scores (0-1) from detector
            
        Returns:
            DataFrame with risk assessment results
        """
        results = []

        for idx, row in features_df.iterrows():
            consumer_id = row["consumer_id"]
            
            # Get component scores
            classifier_prob = classifier_predictions[idx]
            anomaly_score = anomaly_scores[idx]
            tamper_score = min(1.0, row.get("tamper_flag_freq", 0) / 10)  # Normalize
            transformer_mismatch = abs(row.get("transformer_mismatch_contribution", 0))
            transformer_mismatch = min(1.0, transformer_mismatch)  # Normalize to 0-1

            # Combine scores
            combined_score = (
                classifier_prob * self.classifier_weight
                + anomaly_score * self.anomaly_weight
                + tamper_score * self.tamper_weight
                + transformer_mismatch * self.transformer_mismatch_weight
            )

            # Convert to 0-100 scale
            final_risk_score = combined_score * 100

            # Determine category
            risk_category = self._get_risk_category(final_risk_score)

            # Generate reasoning
            reasoning = self._generate_reasoning(
                classifier_prob, anomaly_score, tamper_score, transformer_mismatch
            )

            results.append(
                {
                    "consumer_id": consumer_id,
                    "classifier_probability": classifier_prob,
                    "anomaly_score": anomaly_score,
                    "final_risk_score": final_risk_score,
                    "risk_category": risk_category,
                    "tamper_indicator": row.get("meter_tamper_flag", False),
                    "transformer_mismatch": transformer_mismatch,
                    "reasoning": reasoning,
                }
            )

        return pd.DataFrame(results)

    def _get_risk_category(self, score: float) -> str:
        """Map score to risk category."""
        if score < RISK_SCORE_THRESHOLDS["low"][1]:
            return "low"
        elif score < RISK_SCORE_THRESHOLDS["medium"][1]:
            return "medium"
        else:
            return "high"

    def _generate_reasoning(
        self, classifier_prob: float, anomaly_score: float, tamper_score: float, transformer_mismatch: float
    ) -> str:
        """Generate explanatory text for the risk score."""
        reasons = []

        if classifier_prob > 0.6:
            reasons.append(f"Classifier detected theft pattern (confidence: {classifier_prob:.2%})")

        if anomaly_score > 0.7:
            reasons.append("Usage pattern is anomalous compared to peer group")

        if tamper_score > 0.3:
            reasons.append("Meter tampering flags detected")

        if transformer_mismatch > 0.2:
            reasons.append("Significant mismatch between transformer output and metered consumption")

        if len(reasons) == 0:
            reasons.append("Consumer appears normal based on all indicators")

        return "; ".join(reasons)

    def adjust_rule_based_score(
        self, features_df: pd.DataFrame, risk_scores_df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Apply rule-based adjustments to ML scores.
        Rules from the original prompt:
        - High temp + low usage -> suspicious
        - Load shedding -> reduce suspicion
        - etc.
        """
        adjusted_scores = risk_scores_df.copy()

        for idx, row in features_df.iterrows():
            consumer_id = row["consumer_id"]
            
            # Find corresponding risk score row
            risk_idx = adjusted_scores[adjusted_scores["consumer_id"] == consumer_id].index
            if len(risk_idx) == 0:
                continue

            risk_idx = risk_idx[0]
            current_score = adjusted_scores.loc[risk_idx, "final_risk_score"]

            # Rule 1: High deviation from historical average is suspicious
            historical_dev = row.get("historical_deviation", 0)
            if historical_dev < -0.5:  # Much lower usage than stated
                current_score += 15

            # Rule 2: Night usage anomaly (should be low)
            night_day_ratio = row.get("night_day_ratio", 0)
            if night_day_ratio > 0.8:  # Too much night usage
                current_score += 10

            # Rule 3: Flat usage pattern (low variance)
            std_usage = row.get("std_daily_usage", 0)
            avg_usage = row.get("avg_daily_usage", 1)
            if std_usage / (avg_usage + 1e-6) < 0.1:  # Very flat pattern
                current_score += 8

            # Clamp to 0-100
            current_score = max(0, min(100, current_score))
            adjusted_scores.loc[risk_idx, "final_risk_score"] = current_score
            adjusted_scores.loc[risk_idx, "risk_category"] = self._get_risk_category(current_score)

        return adjusted_scores

    @staticmethod
    def get_high_risk_consumers(
        risk_df: pd.DataFrame, features_df: pd.DataFrame, threshold: float = 70
    ) -> pd.DataFrame:
        """Get consumers above risk threshold with details."""
        high_risk = risk_df[risk_df["final_risk_score"] >= threshold].copy()
        high_risk = high_risk.merge(
            features_df[["consumer_id", "consumer_type", "region_id"]], on="consumer_id"
        )
        return high_risk.sort_values("final_risk_score", ascending=False)

    @staticmethod
    def get_statistics(risk_df: pd.DataFrame) -> Dict:
        """Get summary statistics of risk scores."""
        return {
            "total_consumers": len(risk_df),
            "high_risk_count": len(risk_df[risk_df["risk_category"] == "high"]),
            "medium_risk_count": len(risk_df[risk_df["risk_category"] == "medium"]),
            "low_risk_count": len(risk_df[risk_df["risk_category"] == "low"]),
            "average_risk_score": risk_df["final_risk_score"].mean(),
            "max_risk_score": risk_df["final_risk_score"].max(),
            "min_risk_score": risk_df["final_risk_score"].min(),
        }
