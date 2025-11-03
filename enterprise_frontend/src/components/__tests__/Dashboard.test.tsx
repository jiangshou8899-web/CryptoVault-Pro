import React from 'react';
import { render, screen } from '@testing-library/react';
import { Provider } from 'react-redux';
import { configureStore } from '@reduxjs/toolkit';
import { Dashboard } from '../Dashboard';

// 创建模拟store
const createMockStore = (preloadedState: any = {}) => {
  return configureStore({
    reducer: {
      user: (state = preloadedState.user || {
        profile: null,
        loading: false,
        error: null
      }, action: any) => state,
      admin: (state = preloadedState.admin || {
        stats: {},
        users: [],
        loading: false,
        error: null
      }, action: any) => state
    }
  });
};

describe('Dashboard Component', () => {
  test('renders dashboard for regular user', () => {
    const store = createMockStore({
      user: {
        profile: {
          username: 'testuser',
          email: 'test@example.com',
          vipLevel: 2
        },
        loading: false,
        error: null
      },
      admin: {
        stats: {},
        users: [],
        loading: false,
        error: null
      }
    });

    render(
      <Provider store={store}>
        <Dashboard />
      </Provider>
    );

    expect(screen.getByText('欢迎, testuser!')).toBeInTheDocument();
    expect(screen.getByText('仪表板')).toBeInTheDocument();
  });

  test('renders dashboard for admin user', () => {
    const store = createMockStore({
      user: {
        profile: {
          username: 'adminuser',
          email: 'admin@example.com',
          role: 'admin'
        },
        loading: false,
        error: null
      },
      admin: {
        stats: {
          totalUsers: 100,
          activeUsers: 80,
          totalTransactions: 500
        },
        users: [],
        loading: false,
        error: null
      }
    });

    render(
      <Provider store={store}>
        <Dashboard />
      </Provider>
    );

    expect(screen.getByText('欢迎, adminuser!')).toBeInTheDocument();
    expect(screen.getByText('管理员仪表板')).toBeInTheDocument();
    expect(screen.getByText('总用户数: 100')).toBeInTheDocument();
  });
});