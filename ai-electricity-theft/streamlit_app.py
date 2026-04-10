"""
Streamlit dashboard for electricity theft detection.
Displays data overview, trends, model results, and predictions.
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import json
from pathlib import Path
from datetime import datetime, timedelta
import altair as alt

# Configure page
st.set_page_config(
    page_title="Electricity Theft Detection",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom styling
st.markdown("""
    <style>
    .main {
        padding: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    </style>
    """, unsafe_allow_html=True)


@st.cache_resource
def load_data():
    """Load datasets and model artifacts."""
    try:
        # Load mock data
        mock_data_path = "data/mock/mock_meter_data.csv"
        if Path(mock_data_path).exists():
            mock_data = pd.read_csv(mock_data_path)
        else:
            mock_data = None
        
        # Load processed data
        processed_path = "data/processed/processed_data.csv"
        if Path(processed_path).exists():
            processed_data = pd.read_csv(processed_path)
        else:
            processed_data = None
        
        # Load predictions
        predictions_path = "artifacts/predictions/predictions_with_explanations.csv"
        if Path(predictions_path).exists():
            predictions = pd.read_csv(predictions_path)
        else:
            predictions = None
        
        # Load metrics
        metrics_path = "artifacts/reports/metrics.json"
        if Path(metrics_path).exists():
            with open(metrics_path, "r") as f:
                metrics = json.load(f)
        else:
            metrics = None
        
        return {
            "mock_data": mock_data,
            "processed_data": processed_data,
            "predictions": predictions,
            "metrics": metrics,
        }
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return {
            "mock_data": None,
            "processed_data": None,
            "predictions": None,
            "metrics": None,
        }


def page_overview(data):
    """Dataset overview page."""
    st.header("📊 Dataset Overview")
    
    if data["mock_data"] is not None:
        df = data["mock_data"]
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Records", f"{len(df):,.0f}")
        
        with col2:
            unique_consumers = df["consumer_id"].nunique()
            st.metric("Consumers", f"{unique_consumers:,}")
        
        with col3:
            date_range = pd.to_datetime(df["timestamp"]).max() - pd.to_datetime(df["timestamp"]).min()
            days = date_range.days
            st.metric("Time Period", f"{days} days")
        
        with col4:
            theft_count = df["label"].sum()
            theft_pct = theft_count / len(df) * 100
            st.metric("Suspicious Cases", f"{theft_count:,} ({theft_pct:.1f}%)")
        
        # Consumer type distribution
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Consumer Type Distribution")
            consumer_type_counts = df["consumer_type"].value_counts()
            fig, ax = plt.subplots(figsize=(8, 4))
            ax.pie(consumer_type_counts.values, labels=consumer_type_counts.index, autopct="%1.1f%%")
            st.pyplot(fig)
        
        with col2:
            st.subheader("Label Distribution")
            label_counts = df["label"].value_counts()
            labels_map = {0: "Normal", 1: "Suspicious"}
            fig, ax = plt.subplots(figsize=(8, 4))
            ax.bar([labels_map.get(k, k) for k in label_counts.index], label_counts.values, color=["green", "red"])
            ax.set_ylabel("Count")
            st.pyplot(fig)
        
        # Data sample
        st.subheader("Data Sample")
        st.dataframe(df.head(10))
    else:
        st.warning("Mock data not available. Please run the pipeline first.")


def page_trends(data):
    """Usage trends analysis page."""
    st.header("📈 Usage Trends Analysis")
    
    if data["mock_data"] is not None:
        df = data["mock_data"].copy()
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        
        # Hourly trend
        st.subheader("Average Usage by Hour of Day")
        hourly_avg = df.groupby("hour_of_day")["usage_kwh"].mean()
        fig, ax = plt.subplots(figsize=(12, 4))
        ax.plot(hourly_avg.index, hourly_avg.values, marker="o", linewidth=2)
        ax.set_xlabel("Hour of Day")
        ax.set_ylabel("Average Usage (kWh)")
        ax.grid(True, alpha=0.3)
        st.pyplot(fig)
        
        # Consumer type trend
        st.subheader("Average Usage by Consumer Type")
        type_avg = df.groupby("consumer_type")["usage_kwh"].mean().sort_values()
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.barh(type_avg.index, type_avg.values, color=["green", "blue", "orange"])
        ax.set_xlabel("Average Usage (kWh)")
        st.pyplot(fig)
        
        # Temperature correlation
        st.subheader("Temperature vs Usage Correlation")
        temp_bins = pd.cut(df["temperature_c"], bins=10)
        temp_usage = df.groupby(temp_bins)["usage_kwh"].mean()
        fig, ax = plt.subplots(figsize=(12, 4))
        ax.plot(range(len(temp_usage)), temp_usage.values, marker="o", linewidth=2)
        ax.set_xlabel("Temperature Range")
        ax.set_ylabel("Average Usage (kWh)")
        ax.set_xticks(range(len(temp_usage)))
        st.pyplot(fig)
    else:
        st.warning("Data not available.")


def page_predictions(data):
    """Predictions and suspicious cases page."""
    st.header("🔍 Suspicious Cases Analysis")
    
    if data["predictions"] is not None:
        predictions = data["predictions"]
        
        # Summary metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            suspicious_count = (predictions["prediction_label"] == 1).sum()
            st.metric("Flagged Cases", suspicious_count)
        
        with col2:
            avg_risk = predictions["risk_score"].mean()
            st.metric("Avg Risk Score", f"{avg_risk:.1f}")
        
        with col3:
            max_risk = predictions["risk_score"].max()
            st.metric("Max Risk Score", f"{max_risk}")
        
        with col4:
            if "actual_label" in predictions.columns:
                accuracy = (predictions["prediction_label"] == predictions["actual_label"]).sum() / len(predictions)
                st.metric("Accuracy", f"{accuracy:.1%}")
        
        # Risk score distribution
        st.subheader("Risk Score Distribution")
        fig, ax = plt.subplots(figsize=(12, 4))
        ax.hist(predictions["risk_score"], bins=50, edgecolor="black", color="steelblue")
        ax.set_xlabel("Risk Score")
        ax.set_ylabel("Count")
        ax.axvline(predictions["risk_score"].mean(), color="red", linestyle="--", label="Mean")
        ax.legend()
        st.pyplot(fig)
        
        # Top suspicious consumers
        st.subheader("Top 20 Most Suspicious Cases")
        
        # Create display dataframe
        top_suspicious = predictions.nlargest(20, "risk_score")[
            ["consumer_id", "timestamp", "risk_score", "theft_probability", "explanation"]
        ].copy()
        top_suspicious["theft_probability"] = top_suspicious["theft_probability"].apply(lambda x: f"{x:.1%}")
        
        st.dataframe(top_suspicious, use_container_width=True, height=400)
        
        # Filter and display
        st.subheader("Filter Suspicious Cases")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            min_risk = st.slider("Min Risk Score", 0, 100, 50)
        
        with col2:
            prediction_filter = st.multiselect(
                "Show only:",
                ["Suspicious", "Normal"],
                default=["Suspicious"]
            )
        
        # Apply filters
        filtered = predictions.copy()
        filtered = filtered[filtered["risk_score"] >= min_risk]
        
        if "Suspicious" not in prediction_filter:
            filtered = filtered[filtered["prediction_label"] == 0]
        if "Normal" not in prediction_filter:
            filtered = filtered[filtered["prediction_label"] == 1]
        
        st.write(f"Showing {len(filtered)} records")
        st.dataframe(filtered.head(20), use_container_width=True)
    else:
        st.warning("Predictions not available. Please run the pipeline first.")


def page_model_performance(data):
    """Model performance metrics page."""
    st.header("🤖 Model Performance")
    
    if data["metrics"] is not None:
        metrics = data["metrics"]["results"].get("random_forest", {})
        cr = metrics.get("classification_report", {})
        
        # Performance metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            roc_auc = metrics.get("roc_auc", 0)
            st.metric("ROC-AUC", f"{roc_auc:.4f}")
        
        with col2:
            pr_auc = metrics.get("pr_auc", 0)
            st.metric("PR-AUC", f"{pr_auc:.4f}")
        
        with col3:
            if "1" in cr:
                precision = cr["1"].get("precision", 0)
                st.metric("Precision (Class 1)", f"{precision:.4f}")
        
        with col4:
            if "1" in cr:
                recall = cr["1"].get("recall", 0)
                st.metric("Recall (Class 1)", f"{recall:.4f}")
        
        # Classification Report
        st.subheader("Classification Report")
        if cr:
            st.json(cr)
        
        # Confusion Matrix
        st.subheader("Confusion Matrix")
        cm = np.array(metrics.get("confusion_matrix", [[0, 0], [0, 0]]))
        fig, ax = plt.subplots(figsize=(6, 4))
        sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", ax=ax, 
                   xticklabels=["Normal", "Suspicious"],
                   yticklabels=["Normal", "Suspicious"])
        ax.set_ylabel("True Label")
        ax.set_xlabel("Predicted Label")
        st.pyplot(fig)
        
        # Check for saved evaluation image
        eval_image_path = "artifacts/reports/random_forest_evaluation.png"
        if Path(eval_image_path).exists():
            st.subheader("Detailed Evaluation Plots")
            st.image(eval_image_path, use_column_width=True)
    else:
        st.warning("Model metrics not available. Please run the pipeline first.")


def page_feature_analysis(data):
    """Feature importance and analysis page."""
    st.header("🔬 Feature Analysis")
    
    if data["processed_data"] is not None:
        df = data["processed_data"]
        
        # Feature statistics
        st.subheader("Feature Statistics")
        
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        feature_stats = df[numeric_cols].describe().T
        
        st.dataframe(feature_stats, use_container_width=True)
        
        # Correlation with label
        st.subheader("Feature Correlation with Label")
        
        if "label" in df.columns:
            correlations = df[numeric_cols].corrwith(df["label"]).sort_values(ascending=False)
            
            fig, ax = plt.subplots(figsize=(10, 6))
            correlations.plot(kind="barh", ax=ax)
            ax.set_xlabel("Correlation with Label")
            st.pyplot(fig)
    else:
        st.warning("Processed data not available.")


def page_context_overlays(data):
    """Context overlays page showing religious events, load shedding, etc."""
    st.header("📍 Context & Environmental Factors")
    
    if data["mock_data"] is not None:
        df = data["mock_data"].copy()
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        
        # Flag statistics
        col1, col2, col3 = st.columns(3)
        
        with col1:
            ramadan_pct = df["ramadan_flag"].sum() / len(df) * 100
            st.metric("Ramadan Days", f"{ramadan_pct:.1f}%")
        
        with col2:
            load_shed_pct = df["load_shedding_flag"].sum() / len(df) * 100
            st.metric("Load Shedding Events", f"{load_shed_pct:.1f}%")
        
        with col3:
            holiday_pct = df["holiday_flag"].sum() / len(df) * 100
            st.metric("Holiday Impact", f"{holiday_pct:.1f}%")
        
        # Event impact on usage
        st.subheader("Usage Impact by Environmental Factor")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Ramadan impact
            ramadan_normal = df[df["ramadan_flag"] == 0]["usage_kwh"].mean()
            ramadan_active = df[df["ramadan_flag"] == 1]["usage_kwh"].mean()
            
            fig, ax = plt.subplots(figsize=(8, 4))
            ax.bar(["Normal Days", "Ramadan"], [ramadan_normal, ramadan_active], color=["blue", "green"])
            ax.set_ylabel("Average Usage (kWh)")
            ax.set_title("Ramadan Impact on Usage")
            st.pyplot(fig)
        
        with col2:
            # Load shedding impact
            no_shed = df[df["load_shedding_flag"] == 0]["usage_kwh"].mean()
            with_shed = df[df["load_shedding_flag"] == 1]["usage_kwh"].mean()
            
            fig, ax = plt.subplots(figsize=(8, 4))
            ax.bar(["Normal", "Load Shedding"], [no_shed, with_shed], color=["green", "red"])
            ax.set_ylabel("Average Usage (kWh)")
            ax.set_title("Load Shedding Impact on Usage")
            st.pyplot(fig)
        
        # Timeline visualization
        st.subheader("Timeline of Special Events")
        
        daily_stats = df.groupby(df["timestamp"].dt.date).agg({
            "ramadan_flag": "mean",
            "load_shedding_flag": "mean",
            "festival_period_flag": "mean",
            "holiday_flag": "mean",
            "usage_kwh": "mean",
        }).reset_index()
        
        fig, ax = plt.subplots(figsize=(14, 5))
        ax.plot(daily_stats["timestamp"], daily_stats["usage_kwh"], label="Avg Usage", linewidth=2)
        
        # Overlay events
        for col, color in [("ramadan_flag", "green"), ("load_shedding_flag", "red")]:
            if daily_stats[col].sum() > 0:
                ax.scatter(daily_stats[daily_stats[col] > 0]["timestamp"],
                          daily_stats[daily_stats[col] > 0]["usage_kwh"],
                          color=color, s=100, alpha=0.6, label=col.replace("_flag", ""))
        
        ax.set_xlabel("Date")
        ax.set_ylabel("Average Usage (kWh)")
        ax.legend()
        ax.grid(True, alpha=0.3)
        st.pyplot(fig)
    else:
        st.warning("Data not available.")


def main():
    """Main dashboard app."""
    
    # Header
    st.title("⚡ Electricity Theft Detection Dashboard")
    st.markdown("---")
    
    # Load data
    data = load_data()
    
    # Sidebar navigation
    with st.sidebar:
        st.header("Navigation")
        page = st.radio(
            "Select Page",
            [
                "📊 Overview",
                "📈 Trends",
                "🔍 Predictions",
                "🤖 Model Performance",
                "🔬 Feature Analysis",
                "📍 Context Overlays",
            ]
        )
        
        st.markdown("---")
        
        # Data status
        st.subheader("Data Status")
        st.write("✓ Mock Data" if data["mock_data"] is not None else "✗ Mock Data")
        st.write("✓ Processed Data" if data["processed_data"] is not None else "✗ Processed Data")
        st.write("✓ Predictions" if data["predictions"] is not None else "✗ Predictions")
        st.write("✓ Model Metrics" if data["metrics"] is not None else "✗ Model Metrics")
        
        st.markdown("---")
        st.markdown("**Pipeline Instructions:**")
        st.code("cd backend\npython -m ml.run_pipeline", language="bash")
    
    # Route to pages
    if page == "📊 Overview":
        page_overview(data)
    elif page == "📈 Trends":
        page_trends(data)
    elif page == "🔍 Predictions":
        page_predictions(data)
    elif page == "🤖 Model Performance":
        page_model_performance(data)
    elif page == "🔬 Feature Analysis":
        page_feature_analysis(data)
    elif page == "📍 Context Overlays":
        page_context_overlays(data)
    
    # Footer
    st.markdown("---")
    st.markdown("**Electricity Theft Detection System** | Generated on " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))


if __name__ == "__main__":
    main()
