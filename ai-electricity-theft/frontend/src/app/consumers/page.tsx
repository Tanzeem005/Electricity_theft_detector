'use client';

import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import Button from '@/components/Button';
import { apiClient } from '@/services/api';
import { Consumer } from '@/types';

export default function ConsumersPage() {
  const [consumers, setConsumers] = useState<Consumer[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [page, setPage] = useState(0);
  const pageSize = 50;

  useEffect(() => {
    loadConsumers();
  }, [page]);

  const loadConsumers = async () => {
    try {
      setLoading(true);
      const data = await apiClient.getConsumers(page * pageSize, pageSize);
      setConsumers(data);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setLoading(false);
    }
  };

  const filteredConsumers = consumers.filter((c) =>
    c.consumer_id.toLowerCase().includes(searchTerm.toLowerCase())
  );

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
            <h1 className="text-2xl font-bold text-gray-900">Consumers</h1>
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
          <div className="mb-6">
            <input
              type="text"
              placeholder="Search consumer ID..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>

          {loading ? (
            <p className="text-gray-600">Loading...</p>
          ) : filteredConsumers.length > 0 ? (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b-2 border-gray-200">
                    <th className="px-4 py-3 text-left font-semibold text-gray-700">
                      Consumer ID
                    </th>
                    <th className="px-4 py-3 text-left font-semibold text-gray-700">
                      Type
                    </th>
                    <th className="px-4 py-3 text-left font-semibold text-gray-700">
                      Region
                    </th>
                    <th className="px-4 py-3 text-right font-semibold text-gray-700">
                      Avg Daily Usage
                    </th>
                    <th className="px-4 py-3 text-center font-semibold text-gray-700">
                      Action
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {filteredConsumers.map((consumer) => (
                    <tr key={consumer.consumer_id} className="border-b border-gray-100 hover:bg-gray-50">
                      <td className="px-4 py-3 font-mono text-gray-900">
                        {consumer.consumer_id}
                      </td>
                      <td className="px-4 py-3 text-gray-700 capitalize">
                        {consumer.consumer_type}
                      </td>
                      <td className="px-4 py-3 text-gray-700">{consumer.region_id}</td>
                      <td className="px-4 py-3 text-right text-gray-900">
                        {consumer.historical_avg_daily_usage.toFixed(2)} kWh
                      </td>
                      <td className="px-4 py-3 text-center">
                        <Link href={`/consumers/${consumer.consumer_id}`}>
                          <Button variant="secondary" size="sm">
                            View
                          </Button>
                        </Link>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <p className="text-gray-600">No consumers found</p>
          )}
        </div>
      </main>
    </div>
  );
}
