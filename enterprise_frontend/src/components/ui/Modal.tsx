import React, { useEffect } from 'react';
import styled, { keyframes } from 'styled-components';
import { Button } from './Button';

interface ModalProps {
  isOpen: boolean;
  onClose: () => void;
  title?: string;
  children: React.ReactNode;
  size?: 'sm' | 'md' | 'lg' | 'xl';
  showCloseButton?: boolean;
}

// 模态框动画
const fadeIn = keyframes`
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
`;

const slideIn = keyframes`
  from {
    transform: translateY(-50px);
    opacity: 0;
  }
  to {
    transform: translateY(0);
    opacity: 1;
  }
`;

// 遮罩层
const Overlay = styled.div<{ isOpen: boolean }>`
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  animation: ${fadeIn} 0.2s ease-out;
  
  ${({ isOpen }) => !isOpen && `
    display: none;
  `}
`;

// 模态框容器
const ModalContainer = styled.div<{ size: 'sm' | 'md' | 'lg' | 'xl' }>`
  background: white;
  border-radius: 12px;
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
  max-height: 90vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  animation: ${slideIn} 0.3s ease-out;
  
  ${({ size }) => {
    switch (size) {
      case 'sm':
        return 'width: 320px;';
      case 'lg':
        return 'width: 800px;';
      case 'xl':
        return 'width: 1000px;';
      default: // md
        return 'width: 500px;';
    }
  }}
  
  @media (max-width: 768px) {
    width: 90%;
    margin: 0 16px;
  }
`;

// 模态框头部
const ModalHeader = styled.div`
  padding: 20px 24px;
  border-bottom: 1px solid #e5e7eb;
  display: flex;
  justify-content: space-between;
  align-items: center;
  
  h2 {
    margin: 0;
    font-size: 20px;
    font-weight: 600;
    color: #1f2937;
  }
`;

// 关闭按钮
const CloseButton = styled.button`
  background: none;
  border: none;
  font-size: 24px;
  cursor: pointer;
  color: #9ca3af;
  padding: 0;
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  transition: all 0.2s;
  
  &:hover {
    background: #f3f4f6;
    color: #1f2937;
  }
`;

// 模态框内容
const ModalContent = styled.div`
  padding: 24px;
  overflow-y: auto;
  flex: 1;
`;

// 模态框底部
const ModalFooter = styled.div`
  padding: 16px 24px;
  border-top: 1px solid #e5e7eb;
  display: flex;
  justify-content: flex-end;
  gap: 12px;
`;

export const Modal: React.FC<ModalProps> = ({
  isOpen,
  onClose,
  title,
  children,
  size = 'md',
  showCloseButton = true
}) => {
  // 处理ESC键关闭模态框
  useEffect(() => {
    const handleEscape = (e: KeyboardEvent) => {
      if (e.key === 'Escape' && isOpen) {
        onClose();
      }
    };
    
    document.addEventListener('keydown', handleEscape);
    return () => {
      document.removeEventListener('keydown', handleEscape);
    };
  }, [isOpen, onClose]);
  
  // 防止背景滚动
  useEffect(() => {
    if (isOpen) {
      document.body.style.overflow = 'hidden';
    } else {
      document.body.style.overflow = 'unset';
    }
    
    return () => {
      document.body.style.overflow = 'unset';
    };
  }, [isOpen]);
  
  if (!isOpen) return null;
  
  return (
    <Overlay isOpen={isOpen} onClick={onClose}>
      <ModalContainer 
        size={size} 
        onClick={(e) => e.stopPropagation()}
      >
        <ModalHeader>
          <h2>{title}</h2>
          {showCloseButton && (
            <CloseButton onClick={onClose}>&times;</CloseButton>
          )}
        </ModalHeader>
        
        <ModalContent>
          {children}
        </ModalContent>
        
        <ModalFooter>
          <Button variant="secondary" onClick={onClose}>
            关闭
          </Button>
        </ModalFooter>
      </ModalContainer>
    </Overlay>
  );
};