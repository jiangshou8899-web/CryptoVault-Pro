import { useDispatch, useSelector } from 'react-redux';
import { RootState } from '../store';
import { fetchUserProfile, updateUserProfile } from '../store/userSlice';

interface UserProfileUpdate {
  realName?: string;
  phone?: string;
  bio?: string;
}

export const useUser = () => {
  const dispatch = useDispatch();
  const { profile, loading, error } = useSelector((state: RootState) => state.user);

  const loadUserProfile = async () => {
    try {
      // @ts-ignore
      await dispatch(fetchUserProfile()).unwrap();
      return { success: true };
    } catch (err: any) {
      return { success: false, error: err.message || '获取用户资料失败' };
    }
  };

  const updateProfile = async (data: UserProfileUpdate) => {
    try {
      // @ts-ignore
      await dispatch(updateUserProfile(data)).unwrap();
      return { success: true };
    } catch (err: any) {
      return { success: false, error: err.message || '更新用户资料失败' };
    }
  };

  return {
    profile,
    loading,
    error,
    loadUserProfile,
    updateProfile
  };
};