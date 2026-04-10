"""
Pydantic schemas for request/response validation.
"""
from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List


class ConsumerBase(BaseModel):
    consumer_type: str
    region_id: str
    transformer_id: str
    connected_load: float
    historical_avg_daily_usage: float


class ConsumerCreate(ConsumerBase):
    consumer_id: str
    is_theft: bool = False


class Consumer(ConsumerBase):
    id: int
    consumer_id: str
    is_theft: bool
    created_at: datetime

    class Config:
        from_attributes = True


class MeterReadingBase(BaseModel):
    consumer_id: str
    timestamp: datetime
    voltage: float
    current: float
    power_kwh: float
    power_factor: float
    meter_tamper_flag: bool = False


class MeterReadingCreate(MeterReadingBase):
    reading_id: str


class MeterReading(MeterReadingBase):
    id: int
    reading_id: str
    created_at: datetime

    class Config:
        from_attributes = True


class TransformerReadingBase(BaseModel):
    transformer_id: str
    timestamp: datetime
    total_output_kwh: float


class TransformerReadingCreate(TransformerReadingBase):
    pass


class TransformerReading(TransformerReadingBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class RiskAssessmentBase(BaseModel):
    consumer_id: str
    classifier_probability: float
    anomaly_score: float
    final_risk_score: float
    risk_category: str
    tamper_indicator: bool
    transformer_mismatch: float
    reasoning: str


class RiskAssessment(RiskAssessmentBase):
    id: int
    timestamp: datetime

    class Config:
        from_attributes = True


class ConsumerUsage(BaseModel):
    timestamp: datetime
    power_kwh: float
    meter_tamper_flag: bool


class ConsumerDetail(Consumer):
    recent_readings: List[ConsumerUsage] = []
    latest_risk_assessment: Optional[RiskAssessment] = None


class AnalyticsOverview(BaseModel):
    total_consumers: int
    total_suspicious: int
    high_risk_count: int
    average_risk_score: float
    transformer_mismatch_summary: dict


class ModelMetricsResponse(BaseModel):
    model_type: str
    model_version: str
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    trained_at: datetime


class HighRiskConsumer(BaseModel):
    consumer_id: str
    consumer_type: str
    region_id: str
    risk_score: float
    risk_category: str
    reasoning: str


class MockDataGenerationRequest(BaseModel):
    num_consumers: int = 500
    num_transformers: int = 10
    days_of_data: int = 90
    theft_ratio: float = 0.15
    noise_level: float = 0.05
    random_seed: int = 42
