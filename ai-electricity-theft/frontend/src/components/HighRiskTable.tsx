import React from "react";
import { HighRiskConsumer } from "@/types";

interface HighRiskTableProps {
  consumers: HighRiskConsumer[];
  onConsumerClick?: (consumerId: string) => void;
}

const HighRiskTable: React.FC<HighRiskTableProps> = ({
  consumers,
  onConsumerClick,
}) => {
  const getRiskColor = (category: string) => {
    switch (category) {
      case "high":
        return "text-red-600";
      case "medium":
        return "text-yellow-600";
      case "low":
        return "text-green-600";
      default:
        return "text-gray-600";
    }
  };

  const getRiskBg = (category: string) => {
    switch (category) {
      case "high":
        return "bg-red-50";
      case "medium":
        return "bg-yellow-50";
      case "low":
        return "bg-green-50";
      default:
        return "bg-gray-50";
    }
  };

  return (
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
              Risk Score
            </th>
            <th className="px-4 py-3 text-left font-semibold text-gray-700">
              Category
            </th>
          </tr>
        </thead>
        <tbody>
          {consumers.map((consumer) => (
            <tr
              key={consumer.consumer_id}
              className={`border-b border-gray-100 hover:bg-gray-50 cursor-pointer ${getRiskBg(
                consumer.risk_category
              )}`}
              onClick={() => onConsumerClick?.(consumer.consumer_id)}
            >
              <td className="px-4 py-3 font-mono text-gray-900">
                {consumer.consumer_id}
              </td>
              <td className="px-4 py-3 text-gray-700 capitalize">
                {consumer.consumer_type}
              </td>
              <td className="px-4 py-3 text-gray-700">{consumer.region_id}</td>
              <td className="px-4 py-3 text-right font-semibold text-gray-900">
                {consumer.risk_score.toFixed(1)}
              </td>
              <td className={`px-4 py-3 font-semibold ${getRiskColor(consumer.risk_category)} capitalize`}>
                {consumer.risk_category}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};

export default HighRiskTable;
