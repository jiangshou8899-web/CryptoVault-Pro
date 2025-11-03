import React from 'react';
import styled, { css } from 'styled-components';

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'success' | 'danger' | 'warning' | 'info' | 'outline' | 'text';
  size?: 'small' | 'medium' | 'large';
  fullWidth?: boolean;
  loading?: boolean;
  icon?: React.ReactNode;
}

const StyledButton = styled.button<ButtonProps>`
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border: none;
  border-radius: 6px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease-in-out;
  position: relative;
  overflow: hidden;
  white-space: nowrap;
  text-decoration: none;
  gap: 8px;

  &:disabled {
    cursor: not-allowed;
    opacity: 0.6;
  }

  ${({ fullWidth }) => fullWidth && css`
    width: 100%;
  `}

  ${({ size }) => {
    switch (size) {
      case 'small':
        return css`
          padding: 6px 12px;
          font-size: 12px;
          height: 28px;
        `;
      case 'large':
        return css`
          padding: 12px 24px;
          font-size: 16px;
          height: 48px;
        `;
      case 'medium':
      default:
        return css`
          padding: 8px 16px;
          font-size: 14px;
          height: 36px;
        `;
    }
  }}

  ${({ variant }) => {
    switch (variant) {
      case 'primary':
        return css`
          background: #3b82f6;
          color: white;

          &:hover:not(:disabled) {
            background: #2563eb;
            transform: translateY(-1px);
            box-shadow: 0 4px 6px rgba(59, 130, 246, 0.2);
          }

          &:active:not(:disabled) {
            transform: translateY(0);
          }
        `;
      case 'secondary':
        return css`
          background: #6b7280;
          color: white;

          &:hover:not(:disabled) {
            background: #4b5563;
            transform: translateY(-1px);
            box-shadow: 0 4px 6px rgba(107, 114, 128, 0.2);
          }
        `;
      case 'success':
        return css`
          background: #10b981;
          color: white;

          &:hover:not(:disabled) {
            background: #059669;
            transform: translateY(-1px);
            box-shadow: 0 4px 6px rgba(16, 185, 129, 0.2);
          }
        `;
      case 'danger':
        return css`
          background: #ef4444;
          color: white;

          &:hover:not(:disabled) {
            background: #dc2626;
            transform: translateY(-1px);
            box-shadow: 0 4px 6px rgba(239, 68, 68, 0.2);
          }
        `;
      case 'warning':
        return css`
          background: #f59e0b;
          color: white;

          &:hover:not(:disabled) {
            background: #d97706;
            transform: translateY(-1px);
            box-shadow: 0 4px 6px rgba(245, 158, 11, 0.2);
          }
        `;
      case 'info':
        return css`
          background: #3b82f6;
          color: white;

          &:hover:not(:disabled) {
            background: #2563eb;
            transform: translateY(-1px);
            box-shadow: 0 4px 6px rgba(59, 130, 246, 0.2);
          }
        `;
      case 'outline':
        return css`
          background: transparent;
          color: #3b82f6;
          border: 1px solid #3b82f6;

          &:hover:not(:disabled) {
            background: rgba(59, 130, 246, 0.1);
            transform: translateY(-1px);
          }
        `;
      case 'text':
        return css`
          background: transparent;
          color: #374151;

          &:hover:not(:disabled) {
            background: #f3f4f6;
            transform: translateY(-1px);
          }
        `;
      default:
        return css`
          background: #3b82f6;
          color: white;
        `;
    }
  }}

  ${({ loading }) => loading && css`
    pointer-events: none;

    &::after {
      content: '';
      position: absolute;
      width: 16px;
      height: 16px;
      top: 50%;
      left: 50%;
      margin-top: -8px;
      margin-left: -8px;
      border: 2px solid transparent;
      border-top-color: currentColor;
      border-radius: 50%;
      animation: button-loading-spinner 1s ease infinite;
    }

    @keyframes button-loading-spinner {
      from {
        transform: rotate(0turn);
      }
      to {
        transform: rotate(1turn);
      }
    }
  `}
`;

export const Button: React.FC<ButtonProps> = ({
  children,
  variant = 'primary',
  size = 'medium',
  fullWidth,
  loading,
  icon,
  ...props
}) => {
  return (
    <StyledButton
      variant={variant}
      size={size}
      fullWidth={fullWidth}
      loading={loading}
      {...props}
    >
      {loading ? (
        <>
          <span style={{ visibility: 'hidden' }}>{icon}</span>
          <span style={{ visibility: 'hidden' }}>{children}</span>
        </>
      ) : (
        <>
          {icon && <span>{icon}</span>}
          <span>{children}</span>
        </>
      )}
    </StyledButton>
  );
};