import React from "react";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";

interface ChartData {
  timestamp: string;
  power_kwh: number;
  meter_tamper_flag?: boolean;
}

interface UsageChartProps {
  data: ChartData[];
  title?: string;
}

const UsageChart: React.FC<UsageChartProps> = ({ data, title = "Usage Over Time" }) => {
  // Format data for chart
  const chartData = data.map((item) => ({
    ...item,
    timestamp: new Date(item.timestamp).toLocaleString("en-US", {
      month: "short",
      day: "numeric",
      hour: "2-digit",
    }),
  }));

  return (
    <div className="bg-white p-6 rounded-lg shadow">
      <h3 className="text-lg font-semibold text-gray-900 mb-4">{title}</h3>
      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={chartData}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis
            dataKey="timestamp"
            tick={{ fontSize: 12 }}
            angle={-45}
            height={80}
          />
          <YAxis label={{ value: "Power (kWh)", angle: -90, position: "insideLeft" }} />
          <Tooltip />
          <Legend />
          <Line
            type="monotone"
            dataKey="power_kwh"
            stroke="#0ea5e9"
            dot={false}
            isAnimationActive={false}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
};

export default UsageChart;
