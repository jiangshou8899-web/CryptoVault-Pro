import apiClient from './api';

interface UserStatusUpdate {
  status: string;
  banReason?: string;
}

interface KYCApproval {
  status: 'approved' | 'rejected';
  comment?: string;
}

export const adminService = {
  // 获取管理员统计数据
  async getAdminStats(): Promise<any> {
    const response = await apiClient.get('/admin/stats');
    return response.data;
  },

  // 获取用户列表
  async getUserList(page: number = 1, pageSize: number = 20): Promise<any> {
    const response = await apiClient.get(`/admin/users?page=${page}&page_size=${pageSize}`);
    return response.data;
  },

  // 获取特定用户详情
  async getUserDetails(userId: number): Promise<any> {
    const response = await apiClient.get(`/admin/users/${userId}`);
    return response.data;
  },

  // 更新用户状态
  async updateUserStatus(userId: number, data: UserStatusUpdate): Promise<any> {
    const response = await apiClient.put(`/admin/users/${userId}/status`, data);
    return response.data;
  },

  // 获取KYC申请列表
  async getKYCApplications(page: number = 1, pageSize: number = 20): Promise<any> {
    const response = await apiClient.get(`/admin/kyc?page=${page}&page_size=${pageSize}`);
    return response.data;
  },

  // 审批KYC申请
  async approveKYC(userId: number, data: KYCApproval): Promise<any> {
    const response = await apiClient.put(`/admin/kyc/${userId}/approve`, data);
    return response.data;
  },

  // 获取审计日志
  async getAuditLogs(page: number = 1, pageSize: number = 20): Promise<any> {
    const response = await apiClient.get(`/admin/audit-logs?page=${page}&page_size=${pageSize}`);
    return response.data;
  },

  // 获取系统设置
  async getSystemSettings(): Promise<any> {
    const response = await apiClient.get('/admin/settings');
    return response.data;
  },

  // 更新系统设置
  async updateSystemSettings(data: any): Promise<any> {
    const response = await apiClient.put('/admin/settings', data);
    return response.data;
  }
};