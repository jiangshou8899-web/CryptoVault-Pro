import React from 'react';
import { Navigate } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import { Loading } from '../components/common/Loading';

interface AdminRouteProps {
  children: React.ReactNode;
}

export const AdminRoute: React.FC<AdminRouteProps> = ({ children }) => {
  const { isAuthenticated, isInitialized, user } = useAuth();

  if (!isInitialized) {
    return <Loading fullScreen text="加载中..." />;
  }

  // 检查用户是否有管理员权限
  const isAdmin = user?.role === 'admin' || user?.role === 'super_admin';

  return isAuthenticated && isAdmin ? <>{children}</> : <Navigate to="/dashboard" />;
};