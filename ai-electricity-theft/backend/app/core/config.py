"""
Configuration and constants for the electricity theft detection system.
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Database
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./electricity_theft.db")
DEBUG = os.getenv("DEBUG", "True").lower() == "true"
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# Mock Data
MOCK_DATA_SEED = int(os.getenv("MOCK_DATA_SEED", "42"))
NUM_CONSUMERS = 500
NUM_TRANSFORMERS = 10
DAYS_OF_DATA = 90
THEFT_RATIO = 0.15  # 15% of consumers are thieves
NOISE_LEVEL = 0.05  # 5% noise in data

# Consumer Types
CONSUMER_TYPES = ["residential", "commercial", "industrial"]

# Regions
REGIONS = ["North", "South", "East", "West", "Central"]

# Religious Events (context-aware)
RELIGIOUS_EVENTS = [
    {"name": "Ramadan", "date_range": (60, 90), "usage_multiplier": 0.85},  # Lower usage during fasting
    {"name": "Eid", "date_range": (85, 87), "usage_multiplier": 1.2},  # Higher usage for celebrations
]

# Holidays
HOLIDAYS = {
    "New Year": (1, 1),
    "Independence Day": (14, 8),
}

# Risk Score Thresholds
RISK_SCORE_THRESHOLDS = {
    "low": (0, 40),
    "medium": (40, 70),
    "high": (70, 100),
}

# Feature Names
FEATURE_NAMES = [
    "avg_daily_usage",
    "std_daily_usage",
    "night_day_ratio",
    "usage_trend",
    "tamper_flag_freq",
    "peer_deviation",
    "historical_deviation",
    "transformer_mismatch_contribution",
    "peak_hour_variance",
    "low_temp_high_usage",
]
