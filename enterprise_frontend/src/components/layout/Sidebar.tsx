import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import styled from 'styled-components';

const SidebarContainer = styled.aside<{ isOpen: boolean }>`
  width: 250px;
  background: white;
  box-shadow: 2px 0 4px rgba(0, 0, 0, 0.1);
  position: fixed;
  top: 0;
  left: 0;
  height: 100vh;
  z-index: 90;
  transition: transform 0.3s ease;
  transform: translateX(${props => props.isOpen ? '0' : '-100%'});

  @media (max-width: 768px) {
    transform: translateX(${props => props.isOpen ? '0' : '-100%'});
  }
`;

const SidebarHeader = styled.div`
  padding: 24px;
  border-bottom: 1px solid #f3f4f6;
`;

const CloseButton = styled.button`
  background: none;
  border: none;
  font-size: 24px;
  cursor: pointer;
  color: #6b7280;
  position: absolute;
  top: 16px;
  right: 16px;
  display: none;

  @media (max-width: 768px) {
    display: block;
  }
`;

const NavList = styled.ul`
  list-style: none;
  padding: 0;
  margin: 0;
`;

const NavItem = styled.li`
  border-bottom: 1px solid #f3f4f6;
`;

const NavLink = styled(Link)<{ active?: boolean }>`
  display: flex;
  align-items: center;
  padding: 16px 24px;
  text-decoration: none;
  color: ${props => props.active ? '#3b82f6' : '#6b7280'};
  font-weight: ${props => props.active ? '600' : '400'};
  background: ${props => props.active ? '#eff6ff' : 'transparent'};
  transition: all 0.2s;

  &:hover {
    background: #f9fafb;
    color: #3b82f6;
  }

  svg {
    margin-right: 12px;
    width: 20px;
    height: 20px;
  }
`;

const NavIcon = styled.span`
  margin-right: 12px;
  width: 20px;
  text-align: center;
`;

interface SidebarProps {
  isOpen: boolean;
  toggleSidebar: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({ isOpen, toggleSidebar }) => {
  const location = useLocation();

  const navItems = [
    { path: '/dashboard', label: '仪表板', icon: '📊' },
    { path: '/profile', label: '个人资料', icon: '👤' },
    { path: '/settings', label: '设置', icon: '⚙️' },
    { path: '/admin', label: '管理员面板', icon: '🛡️' },
    { path: '/admin/users', label: '用户管理', icon: '👥' },
    { path: '/admin/kyc', label: 'KYC审批', icon: '✅' },
    { path: '/admin/audit', label: '审计日志', icon: '📋' },
  ];

  return (
    <SidebarContainer isOpen={isOpen}>
      <SidebarHeader>
        <h2 style={{ margin: 0, color: '#1f2937' }}>CryptoVault Pro</h2>
        <p style={{ margin: '4px 0 0 0', color: '#6b7280', fontSize: '14px' }}>
          企业管理系统
        </p>
      </SidebarHeader>

      <CloseButton onClick={toggleSidebar}>
        ×
      </CloseButton>

      <nav>
        <NavList>
          {navItems.map((item) => (
            <NavItem key={item.path}>
              <NavLink 
                to={item.path} 
                active={location.pathname === item.path}
                onClick={toggleSidebar}
              >
                <NavIcon>{item.icon}</NavIcon>
                {item.label}
              </NavLink>
            </NavItem>
          ))}
        </NavList>
      </nav>
    </SidebarContainer>
  );
};