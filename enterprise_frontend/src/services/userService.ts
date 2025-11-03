import apiClient from './api';

interface UserProfileUpdate {
  realName?: string;
  phone?: string;
  bio?: string;
}

interface ChangePasswordData {
  currentPassword: string;
  newPassword: string;
}

export const userService = {
  // 获取用户资料
  async getUserProfile(): Promise<any> {
    const response = await apiClient.get('/users/profile');
    return response.data;
  },

  // 更新用户资料
  async updateUserProfile(data: UserProfileUpdate): Promise<any> {
    const response = await apiClient.put('/users/profile', data);
    return response.data;
  },

  // 更改密码
  async changePassword(data: ChangePasswordData): Promise<any> {
    const response = await apiClient.put('/users/change-password', data);
    return response.data;
  },

  // 获取用户等级信息
  async getUserLevel(): Promise<any> {
    const response = await apiClient.get('/users/level');
    return response.data;
  },

  // 获取用户交易记录
  async getUserTransactions(page: number = 1, pageSize: number = 20): Promise<any> {
    const response = await apiClient.get(`/users/transactions?page=${page}&page_size=${pageSize}`);
    return response.data;
  },

  // 获取用户钱包信息
  async getUserWallets(): Promise<any> {
    const response = await apiClient.get('/users/wallets');
    return response.data;
  },

  // 获取用户通知
  async getUserNotifications(page: number = 1, pageSize: number = 20): Promise<any> {
    const response = await apiClient.get(`/users/notifications?page=${page}&page_size=${pageSize}`);
    return response.data;
  },

  // 标记通知为已读
  async markNotificationAsRead(notificationId: number): Promise<any> {
    const response = await apiClient.put(`/users/notifications/${notificationId}/read`);
    return response.data;
  },

  // 删除通知
  async deleteNotification(notificationId: number): Promise<any> {
    const response = await apiClient.delete(`/users/notifications/${notificationId}`);
    return response.data;
  }
};