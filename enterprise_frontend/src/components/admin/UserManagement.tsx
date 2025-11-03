import React, { useState } from 'react';
import styled from 'styled-components';

const UserManagementContainer = styled.div`
  background: white;
  border-radius: 12px;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
  padding: 24px;
`;

const UserManagementHeader = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
`;

const Title = styled.h3`
  font-size: 18px;
  font-weight: 600;
  color: #1f2937;
  margin: 0;
`;

const SearchInput = styled.input`
  padding: 8px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  font-size: 14px;

  &:focus {
    outline: none;
    border-color: #3b82f6;
    box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
  }
`;

const Table = styled.table`
  width: 100%;
  border-collapse: collapse;
`;

const TableHead = styled.thead`
  background: #f9fafb;
`;

const TableHeader = styled.th`
  padding: 12px 16px;
  text-align: left;
  font-weight: 600;
  color: #6b7280;
  font-size: 14px;
  border-bottom: 1px solid #e5e7eb;
`;

const TableRow = styled.tr`
  &:hover {
    background: #f9fafb;
  }
`;

const TableData = styled.td`
  padding: 12px 16px;
  border-bottom: 1px solid #f3f4f6;
  font-size: 14px;
  color: #374151;
`;

const StatusBadge = styled.span<{ status: string }>`
  padding: 4px 8px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
  
  ${({ status }) => {
    switch (status) {
      case 'active':
        return `
          background: #dcfce7;
          color: #166534;
        `;
      case 'suspended':
        return `
          background: #fef3c7;
          color: #92400e;
        `;
      case 'banned':
        return `
          background: #fee2e2;
          color: #991b1b;
        `;
      default:
        return `
          background: #e5e7eb;
          color: #374151;
        `;
    }
  }}
`;

const ActionButton = styled.button`
  padding: 6px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  background: white;
  font-size: 12px;
  cursor: pointer;
  transition: all 0.2s;

  &:hover {
    background: #f9fafb;
  }

  &:first-child {
    margin-right: 8px;
  }
`;

interface User {
  id: number;
  username: string;
  email: string;
  status: string;
  level: string;
  joinDate: string;
  lastActive: string;
}

interface UserManagementProps {
  users: User[];
}

export const UserManagement: React.FC<UserManagementProps> = ({ users }) => {
  const [searchTerm, setSearchTerm] = useState('');

  const filteredUsers = users.filter(user => 
    user.username.toLowerCase().includes(searchTerm.toLowerCase()) ||
    user.email.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const handleBanUser = (userId: number) => {
    console.log(`Banning user ${userId}`);
    // 实际项目中应调用API
  };

  const handleApproveKYC = (userId: number) => {
    console.log(`Approving KYC for user ${userId}`);
    // 实际项目中应调用API
  };

  return (
    <UserManagementContainer>
      <UserManagementHeader>
        <Title>用户管理</Title>
        <SearchInput
          type="text"
          placeholder="搜索用户..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
        />
      </UserManagementHeader>

      <Table>
        <TableHead>
          <tr>
            <TableHeader>用户</TableHeader>
            <TableHeader>状态</TableHeader>
            <TableHeader>等级</TableHeader>
            <TableHeader>加入时间</TableHeader>
            <TableHeader>最后活跃</TableHeader>
            <TableHeader>操作</TableHeader>
          </tr>
        </TableHead>
        <tbody>
          {filteredUsers.map(user => (
            <TableRow key={user.id}>
              <TableData>
                <div><strong>{user.username}</strong></div>
                <div style={{ color: '#6b7280', fontSize: '12px' }}>{user.email}</div>
              </TableData>
              <TableData>
                <StatusBadge status={user.status.toLowerCase()}>
                  {user.status}
                </StatusBadge>
              </TableData>
              <TableData>{user.level}</TableData>
              <TableData>{user.joinDate}</TableData>
              <TableData>{user.lastActive}</TableData>
              <TableData>
                <ActionButton onClick={() => handleApproveKYC(user.id)}>
                  批准KYC
                </ActionButton>
                <ActionButton onClick={() => handleBanUser(user.id)}>
                  禁用
                </ActionButton>
              </TableData>
            </TableRow>
          ))}
        </tbody>
      </Table>
    </UserManagementContainer>
  );
};