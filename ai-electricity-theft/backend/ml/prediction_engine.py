"""
Prediction and explanation generation for electricity theft detection.
"""

import pandas as pd
import numpy as np
import pickle
import json
from pathlib import Path
from typing import Tuple, Dict
from ml.config import DEFAULT_CONFIG


class PredictionGenerator:
    """Generates predictions and human-readable explanations."""
    
    def __init__(self):
        self.model = None
        self.scaler = None
        self.feature_columns = []
        self.load_artifacts()
    
    def load_artifacts(self):
        """Load trained model and preprocessing artifacts."""
        config = DEFAULT_CONFIG.output
        
        # Load model
        with open(config.random_forest_model_file, "rb") as f:
            self.model = pickle.load(f)
        print(f"Model loaded from {config.random_forest_model_file}")
        
        # Load scaler
        with open(config.scaler_file, "rb") as f:
            self.scaler = pickle.load(f)
        print(f"Scaler loaded from {config.scaler_file}")
        
        # Load feature columns
        with open(config.feature_columns_file, "r") as f:
            self.feature_columns = json.load(f)
        print(f"Feature columns loaded: {len(self.feature_columns)} features")
    
    def generate_predictions(self, df: pd.DataFrame) -> pd.DataFrame:
        """Generate predictions for all records."""
        print("Generating predictions...")
        
        # Prepare features
        X = df[self.feature_columns].fillna(0).values
        X_scaled = self.scaler.transform(X)
        
        # Get predictions
        predictions = self.model.predict(X_scaled)
        probabilities = self.model.predict_proba(X_scaled)[:, 1]
        
        # Calculate risk scores (0-100)
        risk_scores = (probabilities * 100).astype(int)
        
        # Generate explanations
        explanations = []
        for idx, row in df.iterrows():
            explanation = self._generate_explanation(
                row, predictions[idx], probabilities[idx], risk_scores[idx]
            )
            explanations.append(explanation)
        
        # Create output dataframe
        output_df = pd.DataFrame({
            "consumer_id": df["consumer_id"],
            "timestamp": df.get("timestamp", ""),
            "prediction_label": predictions,
            "theft_probability": probabilities,
            "risk_score": risk_scores,
            "explanation": explanations,
        })
        
        # Add actual label if available
        if "label" in df.columns:
            output_df["actual_label"] = df["label"].values
        
        print(f"Generated predictions for {len(output_df)} records")
        print(f"  Suspicious cases (label=1): {(predictions == 1).sum()}")
        print(f"  Average risk score: {risk_scores.mean():.1f}")
        
        return output_df
    
    def _generate_explanation(self, row: pd.Series, prediction: int, 
                             probability: float, risk_score: int) -> str:
        """Generate human-readable explanation for a prediction."""
        
        if prediction == 0:
            return "Normal consumption pattern."
        
        # Prediction is 1 (suspicious/theft-like)
        explanation_parts = []
        
        # Check for specific anomaly patterns
        if row.get("suspicious_low_usage_in_hot_weather_flag", 0) == 1:
            pct_below = ((row.get("expected_usage", 1) - row.get("usage_kwh", 0)) / 
                        row.get("expected_usage", 1) * 100)
            explanation_parts.append(
                f"Usage is {pct_below:.0f}% below expected despite high temperature "
                f"({row.get('temperature_c', 0):.1f}°C) and no load shedding."
            )
        
        if row.get("flatline_usage_flag", 0) == 1:
            explanation_parts.append(
                "Weak usage variation over 7 days suggests artificial suppression "
                "(flatline pattern detected)."
            )
        
        if row.get("abrupt_drop_flag", 0) == 1:
            explanation_parts.append(
                "Sudden usage drop without external cause or outage event."
            )
        
        peer_ratio = row.get("peer_usage_ratio", 1.0)
        if peer_ratio < 0.6:
            explanation_parts.append(
                f"Consumer usage is {(1-peer_ratio)*100:.0f}% lower than similar consumers "
                f"in the same area ({row.get('area_id', 'unknown')})."
            )
        
        pct_deviation = row.get("percentage_deviation", 0)
        if pct_deviation < -40:
            explanation_parts.append(
                f"Usage is {abs(pct_deviation):.0f}% below expected profile."
            )
        
        # If no specific patterns found, use general statement
        if not explanation_parts:
            explanation_parts.append(
                f"Suspicious consumption pattern detected (risk score: {risk_score}/100). "
                f"Probability of theft: {probability*100:.1f}%."
            )
        
        # Combine explanations
        explanation = " ".join(explanation_parts)
        
        # Add confidence note
        if probability > 0.75:
            explanation += " [HIGH CONFIDENCE]"
        elif probability > 0.60:
            explanation += " [MEDIUM CONFIDENCE]"
        
        return explanation
    
    def save_predictions(self, output_df: pd.DataFrame, output_path: str = None):
        """Save predictions to CSV."""
        output_path = output_path or DEFAULT_CONFIG.output.predictions_csv_file
        
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        output_df.to_csv(output_path, index=False)
        print(f"Predictions saved to {output_path}")


def generate_full_predictions(processed_data_path: str = None, output_path: str = None):
    """Generate predictions for the processed dataset."""
    
    processed_data_path = processed_data_path or f"{DEFAULT_CONFIG.processed_data_dir}/processed_data.csv"
    output_path = output_path or DEFAULT_CONFIG.output.predictions_csv_file
    
    # Load processed data
    print(f"Loading processed data from {processed_data_path}...")
    df = pd.read_csv(processed_data_path)
    print(f"Loaded {len(df)} records")
    
    # Generate predictions
    predictor = PredictionGenerator()
    predictions_df = predictor.generate_predictions(df)
    
    # Save predictions
    predictor.save_predictions(predictions_df, output_path)
    
    # Print some statistics
    print("\nPrediction Statistics:")
    print(f"  Total predictions: {len(predictions_df)}")
    print(f"  Suspicious cases: {(predictions_df['prediction_label'] == 1).sum()} "
          f"({(predictions_df['prediction_label'] == 1).sum() / len(predictions_df) * 100:.2f}%)")
    print(f"  Average risk score: {predictions_df['risk_score'].mean():.1f}")
    print(f"  Max risk score: {predictions_df['risk_score'].max()}")
    print(f"  Min risk score: {predictions_df['risk_score'].min()}")
    
    # Print top suspicious cases
    top_suspicious = predictions_df.nlargest(5, "risk_score")
    print("\nTop 5 Most Suspicious Cases:")
    for idx, row in top_suspicious.iterrows():
        print(f"\n  {row['consumer_id']} @ {row['timestamp']}")
        print(f"    Risk Score: {row['risk_score']} | Probability: {row['theft_probability']:.2%}")
        print(f"    Explanation: {row['explanation'][:100]}...")
    
    return predictions_df


if __name__ == "__main__":
    predictions = generate_full_predictions()
    print("\nPrediction generation complete!")
