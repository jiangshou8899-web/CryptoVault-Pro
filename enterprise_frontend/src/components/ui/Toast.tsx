import React, { useEffect, useState } from 'react';
import styled, { keyframes } from 'styled-components';

// Toast类型
type ToastType = 'success' | 'error' | 'warning' | 'info';

interface ToastProps {
  id: string;
  message: string;
  type?: ToastType;
  duration?: number;
  onClose: (id: string) => void;
}

// Toast动画
const toastIn = keyframes`
  from {
    transform: translateX(100%);
    opacity: 0;
  }
  to {
    transform: translateX(0);
    opacity: 1;
  }
`;

const toastOut = keyframes`
  from {
    transform: translateX(0);
    opacity: 1;
  }
  to {
    transform: translateX(100%);
    opacity: 0;
  }
`;

// Toast容器
const ToastContainer = styled.div<{ type: ToastType; isLeaving: boolean }>`
  position: fixed;
  top: 20px;
  right: 20px;
  padding: 16px 20px;
  border-radius: 8px;
  color: white;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
  min-width: 300px;
  max-width: 400px;
  z-index: 9999;
  animation: ${toastIn} 0.3s ease-out;
  
  ${({ isLeaving }) => isLeaving && `
    animation: ${toastOut} 0.3s ease-out forwards;
  `}
  
  ${({ type }) => {
    switch (type) {
      case 'success':
        return 'background: #10b981;';
      case 'error':
        return 'background: #ef4444;';
      case 'warning':
        return 'background: #f59e0b;';
      case 'info':
        return 'background: #3b82f6;';
      default:
        return 'background: #3b82f6;';
    }
  }}
  
  @media (max-width: 768px) {
    min-width: 250px;
    right: 10px;
    left: 10px;
  }
`;

// 关闭按钮
const CloseButton = styled.button`
  position: absolute;
  top: 8px;
  right: 8px;
  background: none;
  border: none;
  color: white;
  font-size: 18px;
  cursor: pointer;
  padding: 0;
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  transition: background 0.2s;
  
  &:hover {
    background: rgba(255, 255, 255, 0.2);
  }
`;

export const Toast: React.FC<ToastProps> = ({
  id,
  message,
  type = 'info',
  duration = 3000,
  onClose
}) => {
  const [isLeaving, setIsLeaving] = useState(false);
  
  useEffect(() => {
    const timer = setTimeout(() => {
      handleClose();
    }, duration);
    
    return () => {
      clearTimeout(timer);
    };
  }, [duration, onClose, id]);
  
  const handleClose = () => {
    setIsLeaving(true);
    setTimeout(() => {
      onClose(id);
    }, 300);
  };
  
  return (
    <ToastContainer type={type} isLeaving={isLeaving}>
      {message}
      <CloseButton onClick={handleClose}>&times;</CloseButton>
    </ToastContainer>
  );
};

// Toast管理器
interface ToastManagerProps {
  toasts: ToastProps[];
  removeToast: (id: string) => void;
}

export const ToastManager: React.FC<ToastManagerProps> = ({ toasts, removeToast }) => {
  return (
    <>
      {toasts.map((toast) => (
        <Toast
          key={toast.id}
          {...toast}
          onClose={removeToast}
        />
      ))}
    </>
  );
};