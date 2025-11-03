import React from 'react';
import { Profile } from '../components/user/Profile';

export const ProfilePage: React.FC = () => {
  // 模拟用户数据
  const user = {
    username: 'testuser',
    email: 'test@example.com',
    realName: '测试用户',
    phone: '+1234567890',
    level: '黄金',
    bio: '这是一个测试用户'
  };

  return <Profile user={user} />;
};