import { createSlice, PayloadAction, createAsyncThunk } from '@reduxjs/toolkit'
import { RootState } from '.'

// 用户类型定义
export interface User {
  id: number
  username: string
  email: string
  real_name?: string
  avatar_url?: string
  bio?: string
  vip_level: number
  total_trading_volume: number
  total_transactions: number
  status: string
  created_at: string
  last_login_at?: string
}

// 定义状态类型
interface UserState {
  currentUser: User | null
  loading: boolean
  error: string | null
  dashboardData: any
}

// 初始状态
const initialState: UserState = {
  currentUser: JSON.parse(localStorage.getItem('user') || 'null'),
  loading: false,
  error: null,
  dashboardData: null
}

// 异步操作 - 获取当前用户资料
export const fetchCurrentUser = createAsyncThunk(
  'user/fetchCurrentUser',
  async (_, { rejectWithValue }) => {
    try {
      const token = localStorage.getItem('access_token')
      const response = await fetch('/api/v1/users/me', {
        headers: { 
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      })
      
      if (!response.ok) {
        const errorData = await response.json()
        return rejectWithValue(errorData.detail || '获取用户信息失败')
      }
      
      return response.json()
    } catch (error: any) {
      return rejectWithValue(error.message || '网络错误')
    }
  }
)

// 异步操作 - 更新用户资料
export const updateUserProfile = createAsyncThunk(
  'user/updateUserProfile',
  async (userData: Partial<User>, { rejectWithValue }) => {
    try {
      const token = localStorage.getItem('access_token')
      const response = await fetch('/api/v1/users/me', {
        method: 'PUT',
        headers: { 
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(userData)
      })
      
      if (!response.ok) {
        const errorData = await response.json()
        return rejectWithValue(errorData.detail || '更新用户信息失败')
      }
      
      return response.json()
    } catch (error: any) {
      return rejectWithValue(error.message || '网络错误')
    }
  }
)

// 异步操作 - 获取仪表板数据
export const fetchDashboardData = createAsyncThunk(
  'user/fetchDashboardData',
  async (_, { rejectWithValue }) => {
    try {
      // 模拟API调用
      // 实际应用中应该调用真实API
      await new Promise(resolve => setTimeout(resolve, 1000))
      
      return {
        stats: {
          account_balance: 12500.75,
          total_trading_volume: 1250000,
          total_transactions: 128,
          referral_rewards: 320.50,
          referral_count: 5
        },
        chartData: {
          trading: [
            { date: '今天', volume: 12500 },
            { date: '昨天', volume: 18900 },
            { date: '前天', volume: 15600 },
            { date: '上周', volume: 9800 },
            { date: '两周前', volume: 21000 }
          ],
          portfolio: [
            { name: 'BTC', value: 45, color: '#F7931A' },
            { name: 'ETH', value: 35, color: '#627EEA' },
            { name: '稳定币', value: 20, color: '#26A69A' }
          ]
        }
      }
    } catch (error: any) {
      return rejectWithValue(error.message || '获取仪表板数据失败')
    }
  }
)

// 创建切片
const userSlice = createSlice({
  name: 'user',
  initialState,
  reducers: {
    clearUser: (state) => {
      state.currentUser = null
      state.dashboardData = null
    }
  },
  extraReducers: (builder) => {
    builder
      // 获取当前用户处理
      .addCase(fetchCurrentUser.pending, (state) => {
        state.loading = true
        state.error = null
      })
      .addCase(fetchCurrentUser.fulfilled, (state, action) => {
        state.loading = false
        state.currentUser = action.payload
        localStorage.setItem('user', JSON.stringify(action.payload))
      })
      .addCase(fetchCurrentUser.rejected, (state, action) => {
        state.loading = false
        state.error = action.payload as string
      })
      // 更新用户资料处理
      .addCase(updateUserProfile.pending, (state) => {
        state.loading = true
        state.error = null
      })
      .addCase(updateUserProfile.fulfilled, (state, action) => {
        state.loading = false
        state.currentUser = action.payload
        localStorage.setItem('user', JSON.stringify(action.payload))
      })
      .addCase(updateUserProfile.rejected, (state, action) => {
        state.loading = false
        state.error = action.payload as string
      })
      // 获取仪表板数据处理
      .addCase(fetchDashboardData.pending, (state) => {
        state.loading = true
        state.error = null
      })
      .addCase(fetchDashboardData.fulfilled, (state, action) => {
        state.loading = false
        state.dashboardData = action.payload
      })
      .addCase(fetchDashboardData.rejected, (state, action) => {
        state.loading = false
        state.error = action.payload as string
      })
  }
})

export const { clearUser } = userSlice.actions

export default userSlice.reducer

// 选择器
export const selectCurrentUser = (state: RootState) => state.user.currentUser
export const selectUserLoading = (state: RootState) => state.user.loading
export const selectUserError = (state: RootState) => state.user.error
export const selectDashboardData = (state: RootState) => state.user.dashboardData