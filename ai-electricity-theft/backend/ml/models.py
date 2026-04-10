"""
Machine learning models for theft detection.
Includes supervised classifier and anomaly detection.
"""
import pickle
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Tuple, Dict
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.preprocessing import StandardScaler

from app.core.config import FEATURE_NAMES


class SupervisedClassifier:
    """Supervised classification model for theft detection."""

    def __init__(self, model_type: str = "random_forest"):
        self.model_type = model_type
        self.model = None
        self.scaler = StandardScaler()
        self.feature_names = []
        self.metrics = {}

    def train(
        self, features_df: pd.DataFrame, test_size: float = 0.2, random_state: int = 42
    ) -> Dict:
        """Train the classifier."""
        # Prepare data
        X = features_df.drop(columns=["consumer_id", "consumer_type", "region_id", "is_theft"])
        y = features_df["is_theft"]

        self.feature_names = X.columns.tolist()

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )

        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)

        # Train model
        if self.model_type == "logistic_regression":
            self.model = LogisticRegression(max_iter=1000, random_state=random_state)
        elif self.model_type == "random_forest":
            self.model = RandomForestClassifier(n_estimators=100, random_state=random_state)
        else:
            raise ValueError(f"Unknown model type: {self.model_type}")

        self.model.fit(X_train_scaled, y_train)

        # Evaluate
        y_pred = self.model.predict(X_test_scaled)
        y_pred_proba = self.model.predict_proba(X_test_scaled)[:, 1]

        self.metrics = {
            "accuracy": accuracy_score(y_test, y_pred),
            "precision": precision_score(y_test, y_pred),
            "recall": recall_score(y_test, y_pred),
            "f1_score": f1_score(y_test, y_pred),
        }

        print(f"Classifier ({self.model_type}) trained:")
        for metric, value in self.metrics.items():
            print(f"  {metric}: {value:.4f}")

        return self.metrics

    def predict(self, features_df: pd.DataFrame) -> np.ndarray:
        """Predict theft probability (0-1)."""
        X = features_df[self.feature_names]
        X_scaled = self.scaler.transform(X)
        return self.model.predict_proba(X_scaled)[:, 1]

    def get_feature_importance(self) -> Dict[str, float]:
        """Get feature importance scores."""
        if self.model_type == "random_forest" and hasattr(self.model, "feature_importances_"):
            importance_dict = {
                name: score
                for name, score in zip(self.feature_names, self.model.feature_importances_)
            }
            return sorted(importance_dict.items(), key=lambda x: x[1], reverse=True)
        return {}

    def save(self, path: str = "data/models/classifier.pkl"):
        """Save model to disk."""
        output_dir = Path(path).parent
        output_dir.mkdir(parents=True, exist_ok=True)

        model_data = {
            "model": self.model,
            "scaler": self.scaler,
            "feature_names": self.feature_names,
            "model_type": self.model_type,
        }

        with open(path, "wb") as f:
            pickle.dump(model_data, f)

        print(f"Classifier saved to {path}")

    @staticmethod
    def load(path: str = "data/models/classifier.pkl") -> "SupervisedClassifier":
        """Load model from disk."""
        with open(path, "rb") as f:
            model_data = pickle.load(f)

        classifier = SupervisedClassifier(model_type=model_data["model_type"])
        classifier.model = model_data["model"]
        classifier.scaler = model_data["scaler"]
        classifier.feature_names = model_data["feature_names"]

        return classifier


class AnomalyDetector:
    """Unsupervised anomaly detection using Isolation Forest."""

    def __init__(self, contamination: float = 0.15):
        self.model = None
        self.scaler = StandardScaler()
        self.feature_names = []
        self.contamination = contamination

    def train(self, features_df: pd.DataFrame, random_state: int = 42):
        """Train the anomaly detector."""
        X = features_df.drop(columns=["consumer_id", "consumer_type", "region_id", "is_theft"])
        self.feature_names = X.columns.tolist()

        X_scaled = self.scaler.fit_transform(X)

        self.model = IsolationForest(contamination=self.contamination, random_state=random_state)
        self.model.fit(X_scaled)

        # Get anomaly scores
        scores = self.model.score_samples(X_scaled)
        print(f"Anomaly detector trained. Mean anomaly score: {scores.mean():.4f}")

    def predict_anomaly_score(self, features_df: pd.DataFrame) -> np.ndarray:
        """Get anomaly scores (lower = more anomalous, normalized to 0-1)."""
        X = features_df[self.feature_names]
        X_scaled = self.scaler.transform(X)
        scores = self.model.score_samples(X_scaled)

        # Normalize to 0-1 range (invert: lower score -> higher anomaly probability)
        min_score = scores.min()
        max_score = scores.max()
        normalized = 1 - (scores - min_score) / (max_score - min_score + 1e-6)

        return normalized

    def save(self, path: str = "data/models/anomaly_detector.pkl"):
        """Save model to disk."""
        output_dir = Path(path).parent
        output_dir.mkdir(parents=True, exist_ok=True)

        model_data = {
            "model": self.model,
            "scaler": self.scaler,
            "feature_names": self.feature_names,
        }

        with open(path, "wb") as f:
            pickle.dump(model_data, f)

        print(f"Anomaly detector saved to {path}")

    @staticmethod
    def load(path: str = "data/models/anomaly_detector.pkl") -> "AnomalyDetector":
        """Load model from disk."""
        with open(path, "rb") as f:
            model_data = pickle.load(f)

        detector = AnomalyDetector()
        detector.model = model_data["model"]
        detector.scaler = model_data["scaler"]
        detector.feature_names = model_data["feature_names"]

        return detector
