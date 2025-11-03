import { useState, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { RootState } from '../store';
import { login, logout, refreshAccessToken } from '../store/authSlice';

interface LoginCredentials {
  username: string;
  password: string;
  twoFactorCode?: string;
}

export const useAuth = () => {
  const dispatch = useDispatch();
  const { user, token, isAuthenticated, loading, error } = useSelector((state: RootState) => state.auth);
  const [isInitialized, setIsInitialized] = useState(false);

  // 初始化认证状态
  useEffect(() => {
    const initializeAuth = async () => {
      try {
        // 检查是否有存储的token
        const storedToken = localStorage.getItem('token');
        if (storedToken) {
          // 验证token有效性
          // @ts-ignore
          await dispatch(refreshAccessToken());
        }
      } catch (err) {
        // Token无效，清除
        // @ts-ignore
        dispatch(logout());
      } finally {
        setIsInitialized(true);
      }
    };

    initializeAuth();
  }, [dispatch]);

  const handleLogin = async (credentials: LoginCredentials) => {
    try {
      // @ts-ignore
      const result = await dispatch(login(credentials)).unwrap();
      return { success: true, data: result };
    } catch (err: any) {
      return { success: false, error: err.message || '登录失败' };
    }
  };

  const handleLogout = () => {
    // @ts-ignore
    dispatch(logout());
  };

  return {
    user,
    token,
    isAuthenticated,
    loading,
    error,
    isInitialized,
    login: handleLogin,
    logout: handleLogout
  };
};