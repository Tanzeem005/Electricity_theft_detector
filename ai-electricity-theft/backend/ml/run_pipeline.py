"""
Master orchestration script - runs the complete pipeline end-to-end.
"""

import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from ml.config import DataGenerationConfig, DatasetSize, DEFAULT_CONFIG
from ml.data_generator_v2 import generate_and_save_mock_data
from ml.feature_engineering_v2 import process_raw_data
from ml.training_pipeline_v2 import train_full_pipeline
from ml.prediction_engine import generate_full_predictions


def run_full_pipeline(use_small_dataset: bool = False):
    """Run the complete electricity theft detection pipeline."""
    
    print("=" * 60)
    print("ELECTRICITY THEFT DETECTION - FULL PIPELINE")
    print("=" * 60)
    
    # Step 1: Generate mock data
    print("\n[STEP 1/4] GENERATING MOCK DATA")
    print("-" * 60)
    config = DataGenerationConfig(
        dataset_size=DatasetSize.SMALL if use_small_dataset else DatasetSize.FULL_PROTOTYPE
    )
    generate_and_save_mock_data(config)
    
    # Step 2: Process and engineer features
    print("\n[STEP 2/4] FEATURE ENGINEERING")
    print("-" * 60)
    df_processed, feature_cols = process_raw_data()
    
    # Step 3: Train models
    print("\n[STEP 3/4] MODEL TRAINING")
    print("-" * 60)
    models, results, trainer = train_full_pipeline()
    
    # Step 4: Generate predictions
    print("\n[STEP 4/4] GENERATING PREDICTIONS")
    print("-" * 60)
    predictions = generate_full_predictions()
    
    print("\n" + "=" * 60)
    print("PIPELINE COMPLETE!")
    print("=" * 60)
    print("\nGenerated Artifacts:")
    print(f"  - Mock data: {DEFAULT_CONFIG.mock_data_csv}")
    print(f"  - Processed data: {DEFAULT_CONFIG.processed_data_dir}/processed_data.csv")
    print(f"  - Trained model: {DEFAULT_CONFIG.output.random_forest_model_file}")
    print(f"  - Predictions: {DEFAULT_CONFIG.output.predictions_csv_file}")
    print(f"  - Evaluation report: {DEFAULT_CONFIG.output.metrics_json_file}")
    
    return {
        "processed_data": df_processed,
        "models": models,
        "results": results,
        "predictions": predictions,
    }


if __name__ == "__main__":
    # Run with full dataset
    use_small = "--small" in sys.argv
    results = run_full_pipeline(use_small_dataset=use_small)
    
    print("\nPipeline Status: SUCCESS ✓")
