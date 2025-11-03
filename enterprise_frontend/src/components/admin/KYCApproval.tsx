import React, { useState } from 'react';
import styled from 'styled-components';

const KYCContainer = styled.div`
  background: white;
  border-radius: 12px;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
  padding: 24px;
`;

const KYCHeader = styled.div`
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

const FilterButton = styled.button<{ active?: boolean }>`
  padding: 8px 16px;
  border: 1px solid ${props => props.active ? '#3b82f6' : '#e5e7eb'};
  border-radius: 6px;
  background: ${props => props.active ? '#3b82f6' : 'white'};
  color: ${props => props.active ? 'white' : '#374151'};
  font-size: 14px;
  cursor: pointer;
  transition: all 0.2s;

  &:hover {
    background: ${props => props.active ? '#2563eb' : '#f9fafb'};
  }
`;

const DocumentContainer = styled.div`
  display: flex;
  gap: 24px;
  margin-bottom: 24px;
  flex-wrap: wrap;
`;

const DocumentCard = styled.div`
  flex: 1;
  min-width: 300px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  overflow: hidden;
`;

const DocumentHeader = styled.div`
  background: #f9fafb;
  padding: 12px 16px;
  border-bottom: 1px solid #e5e7eb;
  font-weight: 600;
  color: #374151;
`;

const DocumentImage = styled.div`
  height: 200px;
  background: #f3f4f6;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #9ca3af;
`;

const UserInfo = styled.div`
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
  margin-bottom: 24px;
`;

const InfoGroup = styled.div`
  margin-bottom: 16px;
`;

const InfoLabel = styled.div`
  font-size: 12px;
  color: #6b7280;
  margin-bottom: 4px;
`;

const InfoValue = styled.div`
  font-size: 14px;
  color: #374151;
  font-weight: 500;
`;

const ActionButtons = styled.div`
  display: flex;
  gap: 12px;
  justify-content: flex-end;
`;

const ApproveButton = styled.button`
  padding: 10px 20px;
  background: #10b981;
  color: white;
  border: none;
  border-radius: 6px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s;

  &:hover {
    background: #059669;
  }
`;

const RejectButton = styled.button`
  padding: 10px 20px;
  background: #ef4444;
  color: white;
  border: none;
  border-radius: 6px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s;

  &:hover {
    background: #dc2626;
  }
`;

interface KYCDocument {
  id: number;
  type: string;
  url: string;
}

interface KYCUser {
  id: number;
  username: string;
  email: string;
  realName: string;
  idNumber: string;
  address: string;
}

interface KYCApprovalProps {
  user: KYCUser;
  documents: KYCDocument[];
}

export const KYCApproval: React.FC<KYCApprovalProps> = ({ user, documents }) => {
  const [filter, setFilter] = useState('all');

  const handleApprove = () => {
    console.log(`Approving KYC for user ${user.id}`);
    // 实际项目中应调用API
  };

  const handleReject = () => {
    console.log(`Rejecting KYC for user ${user.id}`);
    // 实际项目中应调用API
  };

  return (
    <KYCContainer>
      <KYCHeader>
        <Title>KYC审批</Title>
        <FilterContainer>
          <FilterButton active={filter === 'all'} onClick={() => setFilter('all')}>
            全部
          </FilterButton>
          <FilterButton active={filter === 'pending'} onClick={() => setFilter('pending')}>
            待审批
          </FilterButton>
          <FilterButton active={filter === 'approved'} onClick={() => setFilter('approved')}>
            已批准
          </FilterButton>
          <FilterButton active={filter === 'rejected'} onClick={() => setFilter('rejected')}>
            已拒绝
          </FilterButton>
        </FilterContainer>
      </KYCHeader>

      <UserInfo>
        <InfoGroup>
          <InfoLabel>用户名</InfoLabel>
          <InfoValue>{user.username}</InfoValue>
        </InfoGroup>
        <InfoGroup>
          <InfoLabel>邮箱</InfoLabel>
          <InfoValue>{user.email}</InfoValue>
        </InfoGroup>
        <InfoGroup>
          <InfoLabel>真实姓名</InfoLabel>
          <InfoValue>{user.realName}</InfoValue>
        </InfoGroup>
        <InfoGroup>
          <InfoLabel>身份证号</InfoLabel>
          <InfoValue>{user.idNumber}</InfoValue>
        </InfoGroup>
        <InfoGroup>
          <InfoLabel>地址</InfoLabel>
          <InfoValue>{user.address}</InfoValue>
        </InfoGroup>
      </UserInfo>

      <DocumentContainer>
        {documents.map(doc => (
          <DocumentCard key={doc.id}>
            <DocumentHeader>{doc.type}</DocumentHeader>
            <DocumentImage>
              文档预览区域
            </DocumentImage>
          </DocumentCard>
        ))}
      </DocumentContainer>

      <ActionButtons>
        <RejectButton onClick={handleReject}>拒绝</RejectButton>
        <ApproveButton onClick={handleApprove}>批准</ApproveButton>
      </ActionButtons>
    </KYCContainer>
  );
};