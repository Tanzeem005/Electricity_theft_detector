import axios, { AxiosInstance } from "axios";
import {
  Consumer,
  ConsumerDetail,
  AnalyticsOverview,
  HighRiskConsumer,
  ModelMetrics,
} from "@/types";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

class ApiClient {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: API_URL,
      headers: {
        "Content-Type": "application/json",
      },
    });
  }

  // Health check
  async healthCheck() {
    const response = await this.client.get("/health");
    return response.data;
  }

  // Mock data endpoints
  async generateMockData(params: {
    num_consumers?: number;
    num_transformers?: number;
    days_of_data?: number;
    theft_ratio?: number;
    noise_level?: number;
    random_seed?: number;
  }) {
    const response = await this.client.post("/api/mock-data/generate", params);
    return response.data;
  }

  async getMockDataStatus() {
    const response = await this.client.get("/api/mock-data/status");
    return response.data;
  }

  // Consumer endpoints
  async getConsumers(skip: number = 0, limit: number = 50): Promise<Consumer[]> {
    const response = await this.client.get("/api/consumers", {
      params: { skip, limit },
    });
    return response.data;
  }

  async getConsumerDetail(consumerId: string): Promise<ConsumerDetail> {
    const response = await this.client.get(`/api/consumers/${consumerId}`);
    return response.data;
  }

  async getConsumerUsage(consumerId: string, days: number = 7) {
    const response = await this.client.get(`/api/consumers/${consumerId}/usage`, {
      params: { days },
    });
    return response.data;
  }

  // Analytics endpoints
  async getAnalyticsOverview(): Promise<AnalyticsOverview> {
    const response = await this.client.get("/api/analytics/overview");
    return response.data;
  }

  async getHighRiskConsumers(limit: number = 50): Promise<HighRiskConsumer[]> {
    const response = await this.client.get("/api/analytics/high-risk", {
      params: { limit },
    });
    return response.data;
  }

  async getTransformerMismatch() {
    const response = await this.client.get("/api/analytics/transformer-mismatch");
    return response.data;
  }

  async initializeSystem() {
    // Use direct seeding (fastest and most reliable)
    const seedResult = await this.client.post("/api/mock-data/seed-direct", {});
    
    // Then generate risk assessments
    const riskResult = await this.client.post("/api/model/generate-risk-assessments", {});
    
    return {
      seed: seedResult.data,
      risk: riskResult.data,
    };
  }
}

export const apiClient = new ApiClient();
