'use client';

import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import Card from '@/components/Card';
import HighRiskTable from '@/components/HighRiskTable';
import Button from '@/components/Button';
import { apiClient } from '@/services/api';
import { AnalyticsOverview, HighRiskConsumer } from '@/types';

export default function Dashboard() {
  const [overview, setOverview] = useState<AnalyticsOverview | null>(null);
  const [highRiskConsumers, setHighRiskConsumers] = useState<HighRiskConsumer[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [initLoading, setInitLoading] = useState(false);

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    try {
      setLoading(true);
      setError(null);
      const [overviewData, highRiskData] = await Promise.all([
        apiClient.getAnalyticsOverview(),
        apiClient.getHighRiskConsumers(10),
      ]);
      setOverview(overviewData);
      setHighRiskConsumers(highRiskData);
    } catch (err) {
      setError((err as Error).message);
      console.error('Error loading dashboard:', err);
    } finally {
      setLoading(false);
    }
  };



  const handleInitializeSystem = async () => {
    try {
      setInitLoading(true);
      setError(null);
      await apiClient.initializeSystem();
      // Wait a moment for data to be committed
      setTimeout(() => {
        loadDashboardData();
      }, 1000);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setInitLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <p className="text-lg text-gray-600">Loading dashboard...</p>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 py-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between">
            <h1 className="text-2xl font-bold text-gray-900">
              Electricity Theft Detection
            </h1>
            <div className="flex gap-3">
              <Link href="/consumers">
                <Button size="md" variant="secondary">
                  All Consumers
                </Button>
              </Link>
              <Button
                size="md"
                loading={initLoading}
                onClick={handleInitializeSystem}
                variant="secondary"
              >
                Initialize System
              </Button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 py-8 sm:px-6 lg:px-8">
        {error && (
          <div className="mb-4 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700">
            Error: {error}
          </div>
        )}

        {/* Overview Cards */}
        {overview && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
            <Card
              title="Total Consumers"
              value={overview.total_consumers}
              variant="default"
            />
            <Card
              title="Suspicious Cases"
              value={overview.total_suspicious}
              variant="warning"
              subtitle={`${(
                (overview.total_suspicious / overview.total_consumers) *
                100
              ).toFixed(1)}%`}
            />
            <Card
              title="High Risk"
              value={overview.high_risk_count}
              variant="danger"
              subtitle={`${(
                (overview.high_risk_count / overview.total_consumers) * 100
              ).toFixed(1)}%`}
            />
            <Card
              title="Avg Risk Score"
              value={overview.average_risk_score.toFixed(1)}
              variant="default"
              subtitle="Out of 100"
            />
          </div>
        )}

        {/* High Risk Consumers */}
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-xl font-bold text-gray-900">
              Top High-Risk Consumers
            </h2>
            <Link href="/analytics/high-risk">
              <Button variant="secondary" size="sm">
                View All
              </Button>
            </Link>
          </div>
          {highRiskConsumers.length > 0 ? (
            <HighRiskTable
              consumers={highRiskConsumers}
              onConsumerClick={(id) => (window.location.href = `/consumers/${id}`)}
            />
          ) : (
            <p className="text-gray-600">No high-risk consumers found</p>
          )}
        </div>
      </main>
    </div>
  );
}
