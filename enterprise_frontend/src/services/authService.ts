import apiClient from './api';

interface LoginCredentials {
  username: string;
  password: string;
  twoFactorCode?: string;
}

interface RegisterData {
  username: string;
  email: string;
  password: string;
  phone?: string;
  referralCode?: string;
}

interface AuthResponse {
  token: string;
  refreshToken: string;
  user: any;
}

export const authService = {
  // 用户登录
  async login(credentials: LoginCredentials): Promise<AuthResponse> {
    const response = await apiClient.post('/auth/login', credentials);
    return response.data;
  },

  // 用户注册
  async register(data: RegisterData): Promise<any> {
    const response = await apiClient.post('/auth/register', data);
    return response.data;
  },

  // 刷新访问令牌
  async refreshToken(refreshToken: string): Promise<AuthResponse> {
    const response = await apiClient.post('/auth/refresh', { refresh_token: refreshToken });
    return response.data;
  },

  // 用户登出
  async logout(): Promise<void> {
    await apiClient.post('/auth/logout');
  },

  // 忘记密码
  async forgotPassword(email: string): Promise<any> {
    const response = await apiClient.post('/auth/forgot-password', { email });
    return response.data;
  },

  // 重置密码
  async resetPassword(token: string, newPassword: string): Promise<any> {
    const response = await apiClient.post('/auth/reset-password', { token, new_password: newPassword });
    return response.data;
  },

  // 启用双因素认证
  async enableTwoFactor(): Promise<any> {
    const response = await apiClient.post('/auth/2fa/enable');
    return response.data;
  },

  // 验证双因素认证码
  async verifyTwoFactor(code: string): Promise<any> {
    const response = await apiClient.post('/auth/2fa/verify', { code });
    return response.data;
  }
};