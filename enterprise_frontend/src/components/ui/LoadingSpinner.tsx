import React from 'react';
import styled, { keyframes } from 'styled-components';

interface LoadingSpinnerProps {
  size?: 'sm' | 'md' | 'lg';
  color?: string;
  fullScreen?: boolean;
}

// 旋转动画
const spin = keyframes`
  0% {
    transform: rotate(0deg);
  }
  100% {
    transform: rotate(360deg);
  }
`;

// 旋转器容器
const SpinnerContainer = styled.div<{ fullScreen?: boolean }>`
  display: inline-flex;
  align-items: center;
  justify-content: center;
  
  ${({ fullScreen }) => fullScreen && `
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(255, 255, 255, 0.8);
    z-index: 9999;
  `}
`;

// 旋转器
const Spinner = styled.div<{ size: 'sm' | 'md' | 'lg'; color?: string }>`
  border: 2px solid #e5e7eb;
  border-top: 2px solid ${({ color }) => color || '#3b82f6'};
  border-radius: 50%;
  animation: ${spin} 1s linear infinite;
  
  ${({ size }) => {
    switch (size) {
      case 'sm':
        return `
          width: 16px;
          height: 16px;
          border-width: 2px;
        `;
      case 'lg':
        return `
          width: 48px;
          height: 48px;
          border-width: 4px;
        `;
      default: // md
        return `
          width: 32px;
          height: 32px;
          border-width: 3px;
        `;
    }
  }}
`;

// 加载文本
const LoadingText = styled.span`
  margin-left: 12px;
  color: #6b7280;
  font-size: 14px;
`;

export const LoadingSpinner: React.FC<LoadingSpinnerProps> = ({
  size = 'md',
  color,
  fullScreen = false
}) => {
  return (
    <SpinnerContainer fullScreen={fullScreen}>
      <Spinner size={size} color={color} />
    </SpinnerContainer>
  );
};

export const LoadingOverlay: React.FC<{ 
  loading: boolean; 
  text?: string;
  size?: 'sm' | 'md' | 'lg';
  color?: string;
}> = ({ loading, text, size = 'md', color }) => {
  if (!loading) return null;
  
  return (
    <SpinnerContainer fullScreen>
      <Spinner size={size} color={color} />
      {text && <LoadingText>{text}</LoadingText>}
    </SpinnerContainer>
  );
};