'use client';

import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import Button from '@/components/Button';
import UsageChart from '@/components/UsageChart';
import Card from '@/components/Card';
import { apiClient } from '@/services/api';
import { ConsumerDetail, ConsumerUsage } from '@/types';

interface Params {
  params: {
    id: string;
  };
}

export default function ConsumerDetailPage({ params }: Params) {
  const [consumer, setConsumer] = useState<ConsumerDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadConsumer();
  }, []);

  const loadConsumer = async () => {
    try {
      setLoading(true);
      const data = await apiClient.getConsumerDetail(params.id);
      setConsumer(data);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <p className="text-lg text-gray-600">Loading...</p>
      </div>
    );
  }

  if (!consumer) {
    return (
      <div className="min-h-screen bg-gray-50">
        <div className="max-w-7xl mx-auto px-4 py-8">
          <p className="text-red-600">Consumer not found</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 py-4 sm:px-6 lg:px-8">
          <div className="flex items-center gap-4">
            <Link href="/consumers">
              <Button variant="secondary" size="sm">
                ← Back
              </Button>
            </Link>
            <h1 className="text-2xl font-bold text-gray-900">
              {consumer.consumer_id}
            </h1>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-8 sm:px-6 lg:px-8">
        {error && (
          <div className="mb-4 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700">
            Error: {error}
          </div>
        )}

        {/* Consumer Info Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <Card
            title="Type"
            value={consumer.consumer_type.charAt(0).toUpperCase() + consumer.consumer_type.slice(1)}
          />
          <Card title="Region" value={consumer.region_id} />
          <Card
            title="Transformer"
            value={consumer.transformer_id}
          />
          <Card
            title="Avg Daily Usage"
            value={`${consumer.historical_avg_daily_usage.toFixed(2)} kWh`}
          />
        </div>

        {/* Risk Assessment */}
        {consumer.latest_risk_assessment && (
          <div className="bg-white rounded-lg shadow p-6 mb-8">
            <h2 className="text-xl font-bold text-gray-900 mb-4">
              Risk Assessment
            </h2>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              <Card
                title="Risk Score"
                value={consumer.latest_risk_assessment.final_risk_score.toFixed(1)}
                variant={
                  consumer.latest_risk_assessment.risk_category === 'high'
                    ? 'danger'
                    : consumer.latest_risk_assessment.risk_category === 'medium'
                    ? 'warning'
                    : 'success'
                }
              />
              <Card
                title="Category"
                value={consumer.latest_risk_assessment.risk_category.toUpperCase()}
              />
              <Card
                title="Classifier Prob"
                value={`${(consumer.latest_risk_assessment.classifier_probability * 100).toFixed(1)}%`}
              />
              <Card
                title="Anomaly Score"
                value={`${(consumer.latest_risk_assessment.anomaly_score * 100).toFixed(1)}%`}
              />
            </div>
            <div className="mt-4 p-4 bg-gray-50 rounded border border-gray-200">
              <p className="text-sm font-semibold text-gray-700 mb-2">Reasoning:</p>
              <p className="text-sm text-gray-600">
                {consumer.latest_risk_assessment.reasoning}
              </p>
            </div>
          </div>
        )}

        {/* Usage Chart */}
        {consumer.recent_readings && consumer.recent_readings.length > 0 && (
          <div className="mb-8">
            <UsageChart
              data={consumer.recent_readings}
              title="Recent Usage (Last 7 Days)"
            />
          </div>
        )}
      </main>
    </div>
  );
}
