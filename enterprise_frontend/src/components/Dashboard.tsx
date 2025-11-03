import React, { useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { selectCurrentUser, selectDashboardData, fetchDashboardData } from '../store/userSlice';
import styled from 'styled-components';
import {
  LineChart, Line, BarChart, Bar, PieChart, Pie,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer
} from 'recharts';

const DashboardContainer = styled.div`
  padding: 30px;
  background: #f8fafc;
  min-height: 100vh;
`;

const Header = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
  
  h1 {
    font-size: 32px;
    color: #1f2937;
    margin: 0;
  }
`;

const StatsGrid = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
`;

const StatCard = styled.div`
  background: white;
  padding: 20px;
  border-radius: 12px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  transition: all 0.3s;
  
  &:hover {
    box-shadow: 0 10px 15px rgba(0, 0, 0, 0.1);
    transform: translateY(-4px);
  }
  
  .label {
    color: #6b7280;
    font-size: 14px;
    font-weight: 500;
    margin-bottom: 8px;
  }
  
  .value {
    font-size: 28px;
    font-weight: 700;
    color: #1f2937;
    margin-bottom: 8px;
  }
  
  .change {
    font-size: 12px;
    color: #10b981;
    
    &.negative {
      color: #ef4444;
    }
  }
`;

const ChartsGrid = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
`;

const ChartCard = styled.div`
  background: white;
  padding: 20px;
  border-radius: 12px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  
  h3 {
    margin: 0 0 20px 0;
    color: #1f2937;
    font-size: 18px;
  }
`;

export const Dashboard: React.FC = () => {
  const dispatch = useDispatch();
  const user = useSelector(selectCurrentUser);
  const dashboardData = useSelector(selectDashboardData);
  
  useEffect(() => {
    // 获取仪表板数据
    dispatch(fetchDashboardData() as any);
  }, [dispatch]);
  
  const stats = dashboardData?.stats;
  const chartData = dashboardData?.chartData;
  
  if (!user) {
    return <div>加载中...</div>;
  }
  
  return (
    <DashboardContainer>
      <Header>
        <div>
          <h1>欢迎回来，{user.username}</h1>
          <p style={{ color: '#6b7280', marginTop: '5px' }}>
            等级: {user.vip_level > 0 ? `VIP${user.vip_level}` : '普通用户'}
          </p>
        </div>
      </Header>
      
      <StatsGrid>
        <StatCard>
          <div className="label">账户余额</div>
          <div className="value">${stats?.account_balance?.toFixed(2) || '0.00'}</div>
          <div className="change">↑ 12.5% 相比上周</div>
        </StatCard>
        
        <StatCard>
          <div className="label">总交易量</div>
          <div className="value">${stats?.total_trading_volume?.toLocaleString() || '0'}</div>
          <div className="change">↑ 8.2% 本月</div>
        </StatCard>
        
        <StatCard>
          <div className="label">交易次数</div>
          <div className="value">{stats?.total_transactions || 0}</div>
          <div className="change">本月交易</div>
        </StatCard>
        
        <StatCard>
          <div className="label">推荐奖励</div>
          <div className="value">${(stats?.referral_rewards || 0).toFixed(2)}</div>
          <div className="change">共推荐 {stats?.referral_count || 0} 人</div>
        </StatCard>
      </StatsGrid>
      
      <ChartsGrid>
        <ChartCard>
          <h3>交易量趋势</h3>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={chartData?.trading || []}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" />
              <YAxis />
              <Tooltip />
              <Line type="monotone" dataKey="volume" stroke="#3b82f6" strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        </ChartCard>
        
        <ChartCard>
          <h3>资产配置</h3>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={chartData?.portfolio || []}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={(entry) => `${entry.name}: ${entry.value}%`}
                outerRadius={80}
                fill="#8884d8"
                dataKey="value"
              >
                {chartData?.portfolio?.map((entry: any, index: number) => (
                  <Pie key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </ChartCard>
      </ChartsGrid>
    </DashboardContainer>
  );
};