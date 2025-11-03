import React from 'react';
import styled from 'styled-components';

const LevelContainer = styled.div`
  background: white;
  border-radius: 12px;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
  padding: 24px;
`;

const LevelHeader = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
`;

const LevelTitle = styled.h3`
  margin: 0;
  color: #1f2937;
  font-size: 18px;
`;

const LevelBadge = styled.span`
  padding: 4px 12px;
  background: #fbbf24;
  color: #92400e;
  border-radius: 16px;
  font-size: 14px;
  font-weight: 500;
`;

const ProgressContainer = styled.div`
  margin-bottom: 16px;
`;

const ProgressText = styled.div`
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
  font-size: 14px;
  color: #6b7280;
`;

const ProgressBar = styled.div`
  width: 100%;
  height: 12px;
  background: #e5e7eb;
  border-radius: 6px;
  overflow: hidden;
`;

const ProgressFill = styled.div<{ percentage: number; color: string }>`
  height: 100%;
  background: ${props => props.color};
  width: ${props => props.percentage}%;
  transition: width 0.3s ease;
`;

const NextLevelInfo = styled.div`
  background: #eff6ff;
  border-radius: 8px;
  padding: 16px;
  font-size: 14px;
  color: #374151;
`;

const BenefitsList = styled.ul`
  margin: 12px 0 0 0;
  padding-left: 20px;
  
  li {
    margin-bottom: 8px;
  }
`;

interface LevelProgressProps {
  currentLevel: {
    name: string;
    level: number;
    color: string;
  };
  nextLevel: {
    name: string;
    level: number;
    requirements: {
      tradingVolume: number;
      accountAge: number;
      verification: string;
    };
  };
  progress: {
    current: number;
    target: number;
    percentage: number;
  };
  benefits: string[];
}

export const LevelProgress: React.FC<LevelProgressProps> = ({ 
  currentLevel, 
  nextLevel, 
  progress,
  benefits
}) => {
  return (
    <LevelContainer>
      <LevelHeader>
        <LevelTitle>会员等级</LevelTitle>
        <LevelBadge>{currentLevel.name}</LevelBadge>
      </LevelHeader>
      
      <ProgressContainer>
        <ProgressText>
          <span>升级到 {nextLevel.name}</span>
          <span>{progress.current.toLocaleString()} / {progress.target.toLocaleString()}</span>
        </ProgressText>
        <ProgressBar>
          <ProgressFill 
            percentage={progress.percentage} 
            color={currentLevel.color}
          />
        </ProgressBar>
      </ProgressContainer>
      
      <NextLevelInfo>
        <strong>升级到 {nextLevel.name} 需要:</strong>
        <BenefitsList>
          <li>交易量达到 {nextLevel.requirements.tradingVolume.toLocaleString()} USD</li>
          <li>账户注册满 {nextLevel.requirements.accountAge} 天</li>
          <li>{nextLevel.requirements.verification} 级认证</li>
        </BenefitsList>
      </NextLevelInfo>
      
      <div style={{ marginTop: '20px' }}>
        <h4 style={{ margin: '0 0 12px 0', color: '#374151' }}>等级权益</h4>
        <BenefitsList>
          {benefits.map((benefit, index) => (
            <li key={index}>{benefit}</li>
          ))}
        </BenefitsList>
      </div>
    </LevelContainer>
  );
};