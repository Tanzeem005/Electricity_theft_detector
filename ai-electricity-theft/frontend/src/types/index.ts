export interface Consumer {
  id: number;
  consumer_id: string;
  consumer_type: "residential" | "commercial" | "industrial";
  region_id: string;
  transformer_id: string;
  connected_load: number;
  historical_avg_daily_usage: number;
  is_theft: boolean;
  created_at: string;
}

export interface RiskAssessment {
  id: number;
  consumer_id: string;
  classifier_probability: number;
  anomaly_score: number;
  final_risk_score: number;
  risk_category: "low" | "medium" | "high";
  tamper_indicator: boolean;
  transformer_mismatch: number;
  reasoning: string;
  timestamp: string;
}

export interface ConsumerUsage {
  timestamp: string;
  power_kwh: number;
  meter_tamper_flag: boolean;
}

export interface ConsumerDetail extends Consumer {
  recent_readings: ConsumerUsage[];
  latest_risk_assessment: RiskAssessment | null;
}

export interface AnalyticsOverview {
  total_consumers: number;
  total_suspicious: number;
  high_risk_count: number;
  average_risk_score: number;
  transformer_mismatch_summary: Record<string, any>;
}

export interface HighRiskConsumer {
  consumer_id: string;
  consumer_type: string;
  region_id: string;
  risk_score: number;
  risk_category: string;
  reasoning: string;
}

export interface MeterReading {
  timestamp: string;
  power_kwh: number;
  voltage: number;
  current: number;
  power_factor: number;
  meter_tamper_flag: boolean;
}

export interface ModelMetrics {
  model_type: string;
  model_version: string;
  accuracy: number;
  precision: number;
  recall: number;
  f1_score: number;
  trained_at: string;
}
