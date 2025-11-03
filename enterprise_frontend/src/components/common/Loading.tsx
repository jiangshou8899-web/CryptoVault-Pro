import React from 'react';
import styled, { keyframes } from 'styled-components';

interface LoadingProps {
  size?: 'small' | 'medium' | 'large';
  color?: string;
  fullScreen?: boolean;
  text?: string;
}

const spin = keyframes`
  0% {
    transform: rotate(0deg);
  }
  100% {
    transform: rotate(360deg);
  }
`;

const LoadingContainer = styled.div<{ fullScreen?: boolean }>`
  display: flex;
  flex-direction: column;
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

const Spinner = styled.div<{ size: 'small' | 'medium' | 'large'; color?: string }>`
  border: 2px solid #e5e7eb;
  border-top: 2px solid ${({ color }) => color || '#3b82f6'};
  border-radius: 50%;
  animation: ${spin} 1s linear infinite;
  
  ${({ size }) => {
    switch (size) {
      case 'small':
        return `
          width: 24px;
          height: 24px;
          border-width: 2px;
        `;
      case 'large':
        return `
          width: 64px;
          height: 64px;
          border-width: 4px;
        `;
      case 'medium':
      default:
        return `
          width: 40px;
          height: 40px;
          border-width: 3px;
        `;
    }
  }}
`;

const LoadingText = styled.span`
  margin-top: 12px;
  color: #6b7280;
  font-size: 14px;
`;

export const Loading: React.FC<LoadingProps> = ({
  size = 'medium',
  color,
  fullScreen = false,
  text
}) => {
  return (
    <LoadingContainer fullScreen={fullScreen}>
      <Spinner size={size} color={color} />
      {text && <LoadingText>{text}</LoadingText>}
    </LoadingContainer>
  );
};