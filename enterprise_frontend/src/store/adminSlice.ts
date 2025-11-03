import { createSlice, PayloadAction, createAsyncThunk } from '@reduxjs/toolkit'
import { RootState } from '.'

// 定义状态类型
interface AdminState {
  dashboardData: any
  users: any[]
  auditLogs: any[]
  loading: boolean
  error: string | null
}

// 初始状态
const initialState: AdminState = {
  dashboardData: null,
  users: [],
  auditLogs: [],
  loading: false,
  error: null
}

// 异步操作 - 获取管理员仪表板数据
export const fetchAdminDashboard = createAsyncThunk(
  'admin/fetchAdminDashboard',
  async (_, { rejectWithValue }) => {
    try {
      const token = localStorage.getItem('access_token')
      const response = await fetch('/api/v1/admin/dashboard', {
        headers: { 
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      })
      
      if (!response.ok) {
        const errorData = await response.json()
        return rejectWithValue(errorData.detail || '获取管理员仪表板数据失败')
      }
      
      return response.json()
    } catch (error: any) {
      return rejectWithValue(error.message || '网络错误')
    }
  }
)

// 异步操作 - 获取用户列表
export const fetchUsers = createAsyncThunk(
  'admin/fetchUsers',
  async (_, { rejectWithValue }) => {
    try {
      // 模拟API调用
      await new Promise(resolve => setTimeout(resolve, 1000))
      
      // 返回模拟数据
      return [
        { id: 1, username: 'user1', email: 'user1@example.com', status: 'ACTIVE', kyc_status: 'APPROVED', created_at: '2023-01-15' },
        { id: 2, username: 'user2', email: 'user2@example.com', status: 'ACTIVE', kyc_status: 'PENDING', created_at: '2023-02-20' },
        { id: 3, username: 'user3', email: 'user3@example.com', status: 'FROZEN', kyc_status: 'REJECTED', created_at: '2023-03-10' },
        { id: 4, username: 'user4', email: 'user4@example.com', status: 'ACTIVE', kyc_status: 'APPROVED', created_at: '2023-04-05' },
        { id: 5, username: 'user5', email: 'user5@example.com', status: 'SUSPENDED', kyc_status: 'PENDING', created_at: '2023-05-12' }
      ]
    } catch (error: any) {
      return rejectWithValue(error.message || '获取用户列表失败')
    }
  }
)

// 异步操作 - 获取审计日志
export const fetchAuditLogs = createAsyncThunk(
  'admin/fetchAuditLogs',
  async (_, { rejectWithValue }) => {
    try {
      const token = localStorage.getItem('access_token')
      const response = await fetch('/api/v1/admin/audit-logs', {
        headers: { 
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      })
      
      if (!response.ok) {
        const errorData = await response.json()
        return rejectWithValue(errorData.detail || '获取审计日志失败')
      }
      
      return response.json()
    } catch (error: any) {
      return rejectWithValue(error.message || '网络错误')
    }
  }
)

// 异步操作 - 禁用用户
export const banUser = createAsyncThunk(
  'admin/banUser',
  async (banData: { user_id: number; reason: string; days: number }, { rejectWithValue }) => {
    try {
      const token = localStorage.getItem('access_token')
      const response = await fetch(`/api/v1/admin/users/${banData.user_id}/ban`, {
        method: 'POST',
        headers: { 
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(banData)
      })
      
      if (!response.ok) {
        const errorData = await response.json()
        return rejectWithValue(errorData.detail || '禁用用户失败')
      }
      
      return response.json()
    } catch (error: any) {
      return rejectWithValue(error.message || '网络错误')
    }
  }
)

// 异步操作 - 批准KYC
export const approveKYC = createAsyncThunk(
  'admin/approveKYC',
  async (kycData: { user_id: number; approved: boolean }, { rejectWithValue }) => {
    try {
      const token = localStorage.getItem('access_token')
      const response = await fetch(`/api/v1/admin/users/${kycData.user_id}/verify-kyc`, {
        method: 'POST',
        headers: { 
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(kycData)
      })
      
      if (!response.ok) {
        const errorData = await response.json()
        return rejectWithValue(errorData.detail || 'KYC审批失败')
      }
      
      return response.json()
    } catch (error: any) {
      return rejectWithValue(error.message || '网络错误')
    }
  }
)

// 创建切片
const adminSlice = createSlice({
  name: 'admin',
  initialState,
  reducers: {
    clearAdmin: (state) => {
      state.dashboardData = null
      state.users = []
      state.auditLogs = []
    }
  },
  extraReducers: (builder) => {
    builder
      // 获取管理员仪表板数据处理
      .addCase(fetchAdminDashboard.pending, (state) => {
        state.loading = true
        state.error = null
      })
      .addCase(fetchAdminDashboard.fulfilled, (state, action) => {
        state.loading = false
        state.dashboardData = action.payload
      })
      .addCase(fetchAdminDashboard.rejected, (state, action) => {
        state.loading = false
        state.error = action.payload as string
      })
      // 获取用户列表处理
      .addCase(fetchUsers.pending, (state) => {
        state.loading = true
        state.error = null
      })
      .addCase(fetchUsers.fulfilled, (state, action) => {
        state.loading = false
        state.users = action.payload
      })
      .addCase(fetchUsers.rejected, (state, action) => {
        state.loading = false
        state.error = action.payload as string
      })
      // 获取审计日志处理
      .addCase(fetchAuditLogs.pending, (state) => {
        state.loading = true
        state.error = null
      })
      .addCase(fetchAuditLogs.fulfilled, (state, action) => {
        state.loading = false
        state.auditLogs = action.payload.logs
      })
      .addCase(fetchAuditLogs.rejected, (state, action) => {
        state.loading = false
        state.error = action.payload as string
      })
  }
})

export const { clearAdmin } = adminSlice.actions

export default adminSlice.reducer

// 选择器
export const selectAdminDashboard = (state: RootState) => state.admin.dashboardData
export const selectAdminUsers = (state: RootState) => state.admin.users
export const selectAuditLogs = (state: RootState) => state.admin.auditLogs
export const selectAdminLoading = (state: RootState) => state.admin.loading
export const selectAdminError = (state: RootState) => state.admin.error