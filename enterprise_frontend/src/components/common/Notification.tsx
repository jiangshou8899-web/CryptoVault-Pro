import React, { useEffect, useState } from 'react';
import styled, { keyframes } from 'styled-components';

type NotificationType = 'success' | 'error' | 'warning' | 'info';

interface NotificationProps {
  id: string;
  message: string;
  type?: NotificationType;
  duration?: number;
  onClose: (id: string) => void;
}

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

const NotificationContainer = styled.div<{ 
  type: NotificationType; 
  isLeaving: boolean 
}>`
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

export const Notification: React.FC<NotificationProps> = ({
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
    <NotificationContainer type={type} isLeaving={isLeaving}>
      {message}
      <CloseButton onClick={handleClose}>&times;</CloseButton>
    </NotificationContainer>
  );
};

// 通知管理器
interface NotificationManagerProps {
  notifications: NotificationProps[];
  removeNotification: (id: string) => void;
}

export const NotificationManager: React.FC<NotificationManagerProps> = ({ 
  notifications, 
  removeNotification 
}) => {
  return (
    <>
      {notifications.map((notification) => (
        <Notification
          key={notification.id}
          {...notification}
          onClose={removeNotification}
        />
      ))}
    </>
  );
};