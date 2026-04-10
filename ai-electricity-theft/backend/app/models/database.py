"""
SQLAlchemy database models for electricity theft detection.
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

Base = declarative_base()


class Consumer(Base):
    """Represents an electricity consumer."""
    __tablename__ = "consumers"
    
    id = Column(Integer, primary_key=True, index=True)
    consumer_id = Column(String, unique=True, index=True)
    consumer_type = Column(String)  # residential, commercial, industrial
    region_id = Column(String)
    transformer_id = Column(String)
    connected_load = Column(Float)  # kW
    historical_avg_daily_usage = Column(Float)  # kWh
    is_theft = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class MeterReading(Base):
    """Represents meter readings from a consumer's meter."""
    __tablename__ = "meter_readings"
    
    id = Column(Integer, primary_key=True, index=True)
    reading_id = Column(String, unique=True, index=True)
    consumer_id = Column(String, ForeignKey("consumers.consumer_id"), index=True)
    timestamp = Column(DateTime, index=True)
    voltage = Column(Float)  # Volts
    current = Column(Float)  # Amperes
    power_kwh = Column(Float)  # Actual consumed power in kWh
    power_factor = Column(Float)
    meter_tamper_flag = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class TransformerReading(Base):
    """Represents transformer output readings."""
    __tablename__ = "transformer_readings"
    
    id = Column(Integer, primary_key=True, index=True)
    transformer_id = Column(String, index=True)
    timestamp = Column(DateTime, index=True)
    total_output_kwh = Column(Float)  # Total output from transformer
    created_at = Column(DateTime, default=datetime.utcnow)


class ModelMetadata(Base):
    """Stores metadata about trained models."""
    __tablename__ = "model_metadata"
    
    id = Column(Integer, primary_key=True, index=True)
    model_type = Column(String)  # classifier, anomaly_detector
    model_version = Column(String)
    accuracy = Column(Float)
    precision = Column(Float)
    recall = Column(Float)
    f1_score = Column(Float)
    trained_at = Column(DateTime, default=datetime.utcnow)


class RiskAssessment(Base):
    """Stores risk assessment results for consumers."""
    __tablename__ = "risk_assessments"
    
    id = Column(Integer, primary_key=True, index=True)
    consumer_id = Column(String, ForeignKey("consumers.consumer_id"), index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    classifier_probability = Column(Float)  # 0-1
    anomaly_score = Column(Float)  # 0-1
    final_risk_score = Column(Float)  # 0-100
    risk_category = Column(String)  # low, medium, high
    tamper_indicator = Column(Boolean)
    transformer_mismatch = Column(Float)  # Contribution to risk
    reasoning = Column(String)  # Explanation of risk
