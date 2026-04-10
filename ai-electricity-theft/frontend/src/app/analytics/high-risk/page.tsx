'use client';

import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import { apiClient } from '@/services/api';
import { Consumer, HighRiskConsumer } from '@/types';
import Button from '@/components/Button';
import HighRiskTable from '@/components/HighRiskTable';

export default function HighRiskPage() {
  const [consumers, setConsumers] = useState<HighRiskConsumer[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadHighRiskConsumers();
  }, []);

  const loadHighRiskConsumers = async () => {
    try {
      setLoading(true);
      const data = await apiClient.getHighRiskConsumers(1000);
      setConsumers(data);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 py-4 sm:px-6 lg:px-8">
          <div className="flex items-center gap-4">
            <Link href="/">
              <Button variant="secondary" size="sm">
                ← Back
              </Button>
            </Link>
            <h1 className="text-2xl font-bold text-gray-900">
              High-Risk Consumers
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

        <div className="bg-white rounded-lg shadow p-6">
          {loading ? (
            <p className="text-gray-600">Loading...</p>
          ) : consumers.length > 0 ? (
            <div>
              <p className="text-sm text-gray-600 mb-4">
                Showing {consumers.length} high-risk consumers
              </p>
              <HighRiskTable
                consumers={consumers}
                onConsumerClick={(id) => (window.location.href = `/consumers/${id}`)}
              />
            </div>
          ) : (
            <p className="text-gray-600">No high-risk consumers found</p>
          )}
        </div>
      </main>
    </div>
  );
}
