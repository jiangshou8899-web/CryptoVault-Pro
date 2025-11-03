import { useDispatch, useSelector } from 'react-redux';
import { RootState } from '../store';
import { fetchAdminStats, fetchUserList, updateUserStatus } from '../store/adminSlice';

interface UserStatusUpdate {
  userId: number;
  status: string;
}

export const useAdmin = () => {
  const dispatch = useDispatch();
  const { stats, users, loading, error } = useSelector((state: RootState) => state.admin);

  const loadAdminStats = async () => {
    try {
      // @ts-ignore
      await dispatch(fetchAdminStats()).unwrap();
      return { success: true };
    } catch (err: any) {
      return { success: false, error: err.message || '获取管理员统计数据失败' };
    }
  };

  const loadUserList = async () => {
    try {
      // @ts-ignore
      await dispatch(fetchUserList()).unwrap();
      return { success: true };
    } catch (err: any) {
      return { success: false, error: err.message || '获取用户列表失败' };
    }
  };

  const changeUserStatus = async (data: UserStatusUpdate) => {
    try {
      // @ts-ignore
      await dispatch(updateUserStatus(data)).unwrap();
      return { success: true };
    } catch (err: any) {
      return { success: false, error: err.message || '更新用户状态失败' };
    }
  };

  return {
    stats,
    users,
    loading,
    error,
    loadAdminStats,
    loadUserList,
    changeUserStatus
  };
};