import React from 'react';
import { render, screen } from '@testing-library/react';
import { Provider } from 'react-redux';
import { configureStore } from '@reduxjs/toolkit';
import { AdminPanel } from '../AdminPanel';

// 创建模拟store
const createMockStore = (preloadedState: any = {}) => {
  return configureStore({
    reducer: {
      admin: (state = preloadedState.admin || {
        stats: {},
        users: [],
        loading: false,
        error: null
      }, action: any) => state
    }
  });
};

describe('AdminPanel Component', () => {
  test('renders admin panel with navigation', () => {
    const store = createMockStore();

    render(
      <Provider store={store}>
        <AdminPanel />
      </Provider>
    );

    expect(screen.getByText('管理员面板')).toBeInTheDocument();
    expect(screen.getByText('仪表板')).toBeInTheDocument();
    expect(screen.getByText('用户管理')).toBeInTheDocument();
    expect(screen.getByText('系统设置')).toBeInTheDocument();
  });

  test('renders dashboard content by default', () => {
    const store = createMockStore({
      admin: {
        stats: {
          totalUsers: 150,
          activeUsers: 120,
          totalTransactions: 750
        },
        users: [],
        loading: false,
        error: null
      }
    });

    render(
      <Provider store={store}>
        <AdminPanel />
      </Provider>
    );

    expect(screen.getByText('管理员仪表板')).toBeInTheDocument();
    expect(screen.getByText('总用户数: 150')).toBeInTheDocument();
    expect(screen.getByText('活跃用户数: 120')).toBeInTheDocument();
    expect(screen.getByText('总交易数: 750')).toBeInTheDocument();
  });
});