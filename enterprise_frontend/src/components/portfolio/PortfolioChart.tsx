import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

interface PortfolioChartProps {
  portfolioId: number;
}

export const PortfolioChart: React.FC<PortfolioChartProps> = ({ portfolioId }) => {
  // 模拟图表数据
  const data = [
    { date: '2023-01', value: 10000 },
    { date: '2023-02', value: 12000 },
    { date: '2023-03', value: 11000 },
    { date: '2023-04', value: 14000 },
    { date: '2023-05', value: 16000 },
    { date: '2023-06', value: 15000 },
  ];

  return (
    <div className="bg-white p-6 rounded-lg shadow mb-8">
      <h3 className="text-lg font-semibold text-gray-800 mb-4">资产价值趋势</h3>
      <div className="h-80">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={data}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="date" />
            <YAxis />
            <Tooltip 
              formatter={(value) => [`$${value}`, '价值']}
              labelFormatter={(label) => `日期: ${label}`}
            />
            <Line 
              type="monotone" 
              dataKey="value" 
              stroke="#3b82f6" 
              strokeWidth={2}
              dot={{ r: 4 }}
              activeDot={{ r: 6 }}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};