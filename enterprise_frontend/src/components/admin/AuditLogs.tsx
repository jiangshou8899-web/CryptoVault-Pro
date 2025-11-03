import React, { useState } from 'react';
import styled from 'styled-components';

const AuditContainer = styled.div`
  background: white;
  border-radius: 12px;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
  padding: 24px;
`;

const AuditHeader = styled.div`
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

const FilterContainer = styled.div`
  display: flex;
  gap: 12px;
`;

const FilterSelect = styled.select`
  padding: 8px 12px;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  font-size: 14px;
  background: white;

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

const ActionBadge = styled.span<{ action: string }>`
  padding: 4px 8px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
  
  ${({ action }) => {
    switch (action.toLowerCase()) {
      case 'login':
        return `
          background: #dbeafe;
          color: #1e40af;
        `;
      case 'create':
        return `
          background: #dcfce7;
          color: #166534;
        `;
      case 'update':
        return `
          background: #fef3c7;
          color: #92400e;
        `;
      case 'delete':
        return `
          background: #fee2e2;
          color: #991b1b;
        `;
      case 'approve':
        return `
          background: #ede9fe;
          color: #5b21b6;
        `;
      default:
        return `
          background: #e5e7eb;
          color: #374151;
        `;
    }
  }}
`;

interface AuditLog {
  id: number;
  admin: string;
  action: string;
  targetUser: string;
  ipAddress: string;
  userAgent: string;
  timestamp: string;
}

interface AuditLogsProps {
  logs: AuditLog[];
}

export const AuditLogs: React.FC<AuditLogsProps> = ({ logs }) => {
  const [actionFilter, setActionFilter] = useState('all');
  const [adminFilter, setAdminFilter] = useState('all');

  const filteredLogs = logs.filter(log => {
    if (actionFilter !== 'all' && log.action.toLowerCase() !== actionFilter) {
      return false;
    }
    if (adminFilter !== 'all' && log.admin !== adminFilter) {
      return false;
    }
    return true;
  });

  // 获取唯一的管理员列表用于筛选
  const admins = Array.from(new Set(logs.map(log => log.admin)));

  return (
    <AuditContainer>
      <AuditHeader>
        <Title>审计日志</Title>
        <FilterContainer>
          <FilterSelect 
            value={actionFilter} 
            onChange={(e) => setActionFilter(e.target.value)}
          >
            <option value="all">所有操作</option>
            <option value="login">登录</option>
            <option value="create">创建</option>
            <option value="update">更新</option>
            <option value="delete">删除</option>
            <option value="approve">审批</option>
          </FilterSelect>
          
          <FilterSelect 
            value={adminFilter} 
            onChange={(e) => setAdminFilter(e.target.value)}
          >
            <option value="all">所有管理员</option>
            {admins.map(admin => (
              <option key={admin} value={admin}>{admin}</option>
            ))}
          </FilterSelect>
        </FilterContainer>
      </AuditHeader>

      <Table>
        <TableHead>
          <tr>
            <TableHeader>管理员</TableHeader>
            <TableHeader>操作</TableHeader>
            <TableHeader>目标用户</TableHeader>
            <TableHeader>IP地址</TableHeader>
            <TableHeader>时间</TableHeader>
          </tr>
        </TableHead>
        <tbody>
          {filteredLogs.map(log => (
            <TableRow key={log.id}>
              <TableData>{log.admin}</TableData>
              <TableData>
                <ActionBadge action={log.action}>
                  {log.action}
                </ActionBadge>
              </TableData>
              <TableData>{log.targetUser}</TableData>
              <TableData>{log.ipAddress}</TableData>
              <TableData>{log.timestamp}</TableData>
            </TableRow>
          ))}
        </tbody>
      </Table>
    </AuditContainer>
  );
};