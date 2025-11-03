import React, { useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { 
  selectAdminDashboard, 
  selectAdminUsers, 
  fetchAdminDashboard, 
  fetchUsers, 
  banUser, 
  approveKYC 
} from '../store/adminSlice';
import styled from 'styled-components';

const AdminContainer = styled.div`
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
`;

const TableContainer = styled.div`
  background: white;
  border-radius: 12px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  overflow: hidden;
  margin-bottom: 30px;
`;

const Table = styled.table`
  width: 100%;
  border-collapse: collapse;
  
  th, td {
    padding: 16px;
    text-align: left;
    border-bottom: 1px solid #e5e7eb;
  }
  
  th {
    background: #f9fafb;
    font-weight: 600;
    color: #374151;
  }
  
  tr:hover {
    background: #f9fafb;
  }
`;

const ActionButton = styled.button`
  padding: 6px 12px;
  border-radius: 6px;
  border: none;
  background: #3b82f6;
  color: white;
  cursor: pointer;
  font-size: 14px;
  margin-right: 8px;
  
  &:hover {
    background: #2563eb;
  }
  
  &.danger {
    background: #ef4444;
    
    &:hover {
      background: #dc2626;
    }
  }
`;

export const AdminPanel: React.FC = () => {
  const dispatch = useDispatch();
  const stats = useSelector(selectAdminDashboard);
  const users = useSelector(selectAdminUsers);
  
  useEffect(() => {
    // 获取管理员仪表板数据
    dispatch(fetchAdminDashboard() as any);
    // 获取用户列表
    dispatch(fetchUsers() as any);
  }, [dispatch]);
  
  const handleBanUser = (userId: number) => {
    // 禁用用户
    dispatch(banUser({ user_id: userId, reason: '违反规定', days: 30 }) as any);
  };
  
  const handleApproveKYC = (userId: number) => {
    // 批准KYC
    dispatch(approveKYC({ user_id: userId, approved: true }) as any);
  };
  
  return (
    <AdminContainer>
      <Header>
        <h1>管理员面板</h1>
      </Header>
      
      <StatsGrid>
        <StatCard>
          <div className="label">总用户数</div>
          <div className="value">{stats?.total_users?.toLocaleString() || '0'}</div>
        </StatCard>
        
        <StatCard>
          <div className="label">活跃用户</div>
          <div className="value">{stats?.active_users?.toLocaleString() || '0'}</div>
        </StatCard>
        
        <StatCard>
          <div className="label">今日注册</div>
          <div className="value">{stats?.today_registrations || '0'}</div>
        </StatCard>
        
        <StatCard>
          <div className="label">总交易量</div>
          <div className="value">${stats?.total_trading_volume?.toLocaleString() || '0'}</div>
        </StatCard>
        
        <StatCard>
          <div className="label">待审批KYC</div>
          <div className="value">{stats?.pending_kyc || '0'}</div>
        </StatCard>
      </StatsGrid>
      
      <TableContainer>
        <Table>
          <thead>
            <tr>
              <th>ID</th>
              <th>用户名</th>
              <th>邮箱</th>
              <th>状态</th>
              <th>KYC状态</th>
              <th>注册日期</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            {users.map((user: any) => (
              <tr key={user.id}>
                <td>{user.id}</td>
                <td>{user.username}</td>
                <td>{user.email}</td>
                <td>{user.status}</td>
                <td>{user.kyc_status}</td>
                <td>{user.created_at}</td>
                <td>
                  <ActionButton onClick={() => handleApproveKYC(user.id)}>
                    批准KYC
                  </ActionButton>
                  <ActionButton className="danger" onClick={() => handleBanUser(user.id)}>
                    禁用
                  </ActionButton>
                </td>
              </tr>
            ))}
          </tbody>
        </Table>
      </TableContainer>
    </AdminContainer>
  );
};