"""
Model training and evaluation pipeline for electricity theft detection.
Trains Random Forest and XGBoost models with comprehensive evaluation.
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    classification_report, confusion_matrix, roc_curve, auc,
    precision_recall_curve, f1_score, precision_score, recall_score
)
from pathlib import Path
import pickle
import json
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
from typing import Tuple, Dict, Any
from ml.config import DEFAULT_CONFIG, ModelTrainingConfig, DataPreprocessingConfig


class ModelTrainer:
    """Trains and evaluates theft detection models."""
    
    def __init__(self, preprocessing_config: DataPreprocessingConfig = None):
        self.preprocessing_config = preprocessing_config or DEFAULT_CONFIG.preprocessing
        self.models = {}
        self.scaler = StandardScaler()
        self.feature_columns = []
    
    def prepare_data(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray, 
                                                       np.ndarray, np.ndarray,
                                                       np.ndarray, np.ndarray,
                                                       Dict]:
        """Prepare data with time-aware or stratified split."""
        print("Preparing data for training...")
        
        # Get features and labels
        exclude_cols = {"consumer_id", "timestamp", "theft_injected_flag", "label"}
        self.feature_columns = [col for col in df.columns if col not in exclude_cols]
        
        X = df[self.feature_columns].fillna(0).values
        y = df["label"].values
        
        print(f"Feature count: {X.shape[1]}")
        print(f"Total samples: {X.shape[0]}")
        print(f"Positive class: {y.sum()} ({y.sum()/len(y):.2%})")
        
        # Time-aware split (if enough data)
        if self.preprocessing_config.use_time_aware_split and "timestamp" in df.columns:
            df_sorted = df.sort_values("timestamp").reset_index(drop=True)
            n = len(df_sorted)
            
            train_end = int(n * self.preprocessing_config.train_ratio)
            val_end = train_end + int(n * self.preprocessing_config.validation_ratio)
            
            X_train = df_sorted.iloc[:train_end][self.feature_columns].fillna(0).values
            y_train = df_sorted.iloc[:train_end]["label"].values
            
            X_val = df_sorted.iloc[train_end:val_end][self.feature_columns].fillna(0).values
            y_val = df_sorted.iloc[train_end:val_end]["label"].values
            
            X_test = df_sorted.iloc[val_end:][self.feature_columns].fillna(0).values
            y_test = df_sorted.iloc[val_end:]["label"].values
        else:
            # Stratified split
            X_train, X_temp, y_train, y_temp = train_test_split(
                X, y, test_size=0.3, random_state=42, stratify=y
            )
            
            X_val, X_test, y_val, y_test = train_test_split(
                X_temp, y_temp, test_size=0.5, random_state=42, stratify=y_temp
            )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_val_scaled = self.scaler.transform(X_val)
        X_test_scaled = self.scaler.transform(X_test)
        
        split_info = {
            "train_size": len(X_train),
            "val_size": len(X_val),
            "test_size": len(X_test),
            "train_positives": y_train.sum(),
            "val_positives": y_val.sum(),
            "test_positives": y_test.sum(),
        }
        
        print(f"\nData split:")
        print(f"  Train: {split_info['train_size']} samples ({split_info['train_positives']} positive)")
        print(f"  Val: {split_info['val_size']} samples ({split_info['val_positives']} positive)")
        print(f"  Test: {split_info['test_size']} samples ({split_info['test_positives']} positive)")
        
        return X_train_scaled, X_val_scaled, X_test_scaled, y_train, y_val, y_test, split_info
    
    def train_random_forest(self, X_train, y_train, X_val, y_val) -> Dict[str, Any]:
        """Train Random Forest model."""
        print("\nTraining Random Forest model...")
        
        config = DEFAULT_CONFIG.model_training
        rf_model = RandomForestClassifier(**config.random_forest_params)
        
        rf_model.fit(X_train, y_train)
        
        # Evaluate on validation set
        y_val_pred = rf_model.predict(X_val)
        y_val_pred_proba = rf_model.predict_proba(X_val)[:, 1]
        
        metrics = {
            "precision": precision_score(y_val, y_val_pred),
            "recall": recall_score(y_val, y_val_pred),
            "f1": f1_score(y_val, y_val_pred),
        }
        
        print(f"  Precision: {metrics['precision']:.4f}")
        print(f"  Recall: {metrics['recall']:.4f}")
        print(f"  F1: {metrics['f1']:.4f}")
        
        self.models["random_forest"] = {
            "model": rf_model,
            "train_metrics": metrics,
        }
        
        return rf_model
    
    def evaluate_models(self, models_dict: Dict[str, Any], X_test, y_test, X_val, y_val) -> Dict:
        """Comprehensive evaluation of all models."""
        print("\nEvaluating models...")
        
        results = {}
        
        for model_name, model_obj in models_dict.items():
            print(f"\n{model_name.upper()} Evaluation:")
            
            # Predictions
            y_pred = model_obj.predict(X_test)
            y_pred_proba = model_obj.predict_proba(X_test)[:, 1]
            
            # Classification metrics
            cm = confusion_matrix(y_test, y_pred)
            cr = classification_report(y_test, y_pred, output_dict=True)
            
            # ROC-AUC
            fpr, tpr, _ = roc_curve(y_test, y_pred_proba)
            roc_auc = auc(fpr, tpr)
            
            # Precision-Recall
            precision, recall, _ = precision_recall_curve(y_test, y_pred_proba)
            pr_auc = auc(recall, precision)
            
            results[model_name] = {
                "confusion_matrix": cm.tolist(),
                "classification_report": cr,
                "roc_auc": float(roc_auc),
                "pr_auc": float(pr_auc),
                "fpr": fpr.tolist(),
                "tpr": tpr.tolist(),
                "precision": precision.tolist(),
                "recall": recall.tolist(),
                "y_pred": y_pred.tolist(),
                "y_pred_proba": y_pred_proba.tolist(),
            }
            
            print(f"  ROC-AUC: {roc_auc:.4f}")
            print(f"  PR-AUC: {pr_auc:.4f}")
            print(f"  Precision: {cr['1']['precision']:.4f}")
            print(f"  Recall: {cr['1']['recall']:.4f}")
            print(f"  F1-Score: {cr['1']['f1-score']:.4f}")
        
        return results
    
    def save_models(self, models_dict: Dict[str, Any]):
        """Save trained models and preprocessing artifacts."""
        print("\nSaving model artifacts...")
        
        config = DEFAULT_CONFIG.output
        
        # Save Random Forest
        if "random_forest" in models_dict:
            with open(config.random_forest_model_file, "wb") as f:
                pickle.dump(models_dict["random_forest"], f)
            print(f"  Random Forest saved to {config.random_forest_model_file}")
        
        # Save scaler
        with open(config.scaler_file, "wb") as f:
            pickle.dump(self.scaler, f)
        print(f"  Scaler saved to {config.scaler_file}")
        
        # Save feature columns
        Path(config.feature_columns_file).parent.mkdir(parents=True, exist_ok=True)
        with open(config.feature_columns_file, "w") as f:
            json.dump(self.feature_columns, f)
        print(f"  Feature columns saved to {config.feature_columns_file}")
    
    def plot_results(self, results: Dict, model_name: str = "random_forest"):
        """Generate evaluation plots."""
        print(f"\nGenerating plots for {model_name}...")
        
        if model_name not in results:
            print(f"  Model {model_name} not in results")
            return
        
        result = results[model_name]
        config = DEFAULT_CONFIG.output
        
        # Create figure with subplots
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        
        # Confusion Matrix
        cm = np.array(result["confusion_matrix"])
        sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", ax=axes[0, 0])
        axes[0, 0].set_title(f"Confusion Matrix - {model_name}")
        axes[0, 0].set_ylabel("True Label")
        axes[0, 0].set_xlabel("Predicted Label")
        
        # ROC Curve
        fpr = result["fpr"]
        tpr = result["tpr"]
        roc_auc = result["roc_auc"]
        axes[0, 1].plot(fpr, tpr, color="darkorange", lw=2, label=f"ROC curve (AUC = {roc_auc:.3f})")
        axes[0, 1].plot([0, 1], [0, 1], color="navy", lw=2, linestyle="--")
        axes[0, 1].set_xlim([0.0, 1.0])
        axes[0, 1].set_ylim([0.0, 1.05])
        axes[0, 1].set_xlabel("False Positive Rate")
        axes[0, 1].set_ylabel("True Positive Rate")
        axes[0, 1].set_title("ROC Curve")
        axes[0, 1].legend(loc="lower right")
        
        # Precision-Recall Curve
        precision = result["precision"]
        recall = result["recall"]
        pr_auc = result["pr_auc"]
        axes[1, 0].plot(recall, precision, color="green", lw=2, label=f"PR curve (AUC = {pr_auc:.3f})")
        axes[1, 0].set_xlabel("Recall")
        axes[1, 0].set_ylabel("Precision")
        axes[1, 0].set_title("Precision-Recall Curve")
        axes[1, 0].legend(loc="upper right")
        axes[1, 0].set_xlim([0.0, 1.0])
        axes[1, 0].set_ylim([0.0, 1.05])
        
        # Classification metrics
        cr = result["classification_report"]
        metrics_text = f"""
        Positive Class Metrics:
        Precision: {cr['1']['precision']:.4f}
        Recall: {cr['1']['recall']:.4f}
        F1-Score: {cr['1']['f1-score']:.4f}
        
        Weighted Metrics:
        Precision: {cr['weighted avg']['precision']:.4f}
        Recall: {cr['weighted avg']['recall']:.4f}
        F1-Score: {cr['weighted avg']['f1-score']:.4f}
        """
        axes[1, 1].text(0.1, 0.5, metrics_text, fontsize=10, family="monospace")
        axes[1, 1].axis("off")
        
        plt.tight_layout()
        
        # Save figure
        Path(config.reports_dir).mkdir(parents=True, exist_ok=True)
        plt.savefig(f"{config.reports_dir}/{model_name}_evaluation.png", dpi=100, bbox_inches="tight")
        print(f"  Evaluation plots saved to {config.reports_dir}/{model_name}_evaluation.png")
        
        plt.close()
    
    def save_evaluation_report(self, results: Dict, split_info: Dict):
        """Save detailed evaluation report."""
        print("\nSaving evaluation reports...")
        
        config = DEFAULT_CONFIG.output
        Path(config.reports_dir).mkdir(parents=True, exist_ok=True)
        
        # Combine results and split info
        report = {
            "timestamp": datetime.now().isoformat(),
            "split_info": split_info,
            "results": {},
        }
        
        for model_name, result in results.items():
            report["results"][model_name] = {
                "roc_auc": result["roc_auc"],
                "pr_auc": result["pr_auc"],
                "classification_report": result["classification_report"],
            }
        
        # Save JSON report
        with open(config.metrics_json_file, "w") as f:
            json.dump(report, f, indent=2)
        
        print(f"  Report saved to {config.metrics_json_file}")


def train_full_pipeline(processed_data_path: str = None) -> Tuple[Dict, Dict, Dict]:
    """Run the complete training pipeline."""
    
    processed_data_path = processed_data_path or f"{DEFAULT_CONFIG.processed_data_dir}/processed_data.csv"
    
    # Load processed data
    print(f"Loading processed data from {processed_data_path}...")
    df = pd.read_csv(processed_data_path)
    print(f"Loaded {len(df)} records")
    
    # Prepare data
    trainer = ModelTrainer()
    X_train, X_val, X_test, y_train, y_val, y_test, split_info = trainer.prepare_data(df)
    
    # Train models
    rf_model = trainer.train_random_forest(X_train, y_train, X_val, y_val)
    
    models_dict = {"random_forest": rf_model}
    
    # Evaluate
    results = trainer.evaluate_models(models_dict, X_test, y_test, X_val, y_val)
    
    # Save artifacts
    trainer.save_models(models_dict)
    
    # Generate plots
    trainer.plot_results(results, "random_forest")
    
    # Save report
    trainer.save_evaluation_report(results, split_info)
    
    return models_dict, results, trainer


if __name__ == "__main__":
    models, results, trainer = train_full_pipeline()
    print("\n" + "="*50)
    print("Training complete!")
    print("="*50)
