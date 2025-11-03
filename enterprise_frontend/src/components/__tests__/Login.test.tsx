import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { Provider } from 'react-redux';
import { configureStore } from '@reduxjs/toolkit';
import { BrowserRouter } from 'react-router-dom';
import { Login } from '../auth/Login';

// 创建模拟store
const createMockStore = (preloadedState: any = {}) => {
  return configureStore({
    reducer: {
      auth: (state = preloadedState.auth || {
        user: null,
        token: null,
        isAuthenticated: false,
        loading: false,
        error: null
      }, action: any) => state
    }
  });
};

// 模拟useNavigate
const mockNavigate = jest.fn();
jest.mock('react-router-dom', () => ({
  ...jest.requireActual('react-router-dom'),
  useNavigate: () => mockNavigate,
}));

describe('Login Component', () => {
  beforeEach(() => {
    mockNavigate.mockClear();
  });

  test('renders login form correctly', () => {
    const store = createMockStore();
    
    render(
      <Provider store={store}>
        <BrowserRouter>
          <Login />
        </BrowserRouter>
      </Provider>
    );

    expect(screen.getByPlaceholderText('输入用户名或邮箱')).toBeInTheDocument();
    expect(screen.getByPlaceholderText('输入密码')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: '登录' })).toBeInTheDocument();
    expect(screen.getByText('忘记密码？')).toBeInTheDocument();
    expect(screen.getByText('没有账户？')).toBeInTheDocument();
  });

  test('shows error message when login fails', async () => {
    const store = createMockStore({
      auth: {
        user: null,
        token: null,
        isAuthenticated: false,
        loading: false,
        error: 'Invalid credentials'
      }
    });

    render(
      <Provider store={store}>
        <BrowserRouter>
          <Login />
        </BrowserRouter>
      </Provider>
    );

    fireEvent.change(screen.getByPlaceholderText('输入用户名或邮箱'), {
      target: { value: 'testuser' }
    });
    
    fireEvent.change(screen.getByPlaceholderText('输入密码'), {
      target: { value: 'wrongpassword' }
    });
    
    fireEvent.click(screen.getByRole('button', { name: '登录' }));
    
    // 等待错误消息显示
    await waitFor(() => {
      expect(screen.getByText('Invalid credentials')).toBeInTheDocument();
    });
  });

  test('navigates to dashboard when logged in', () => {
    const store = createMockStore({
      auth: {
        user: { id: 1, username: 'testuser' },
        token: 'fake-token',
        isAuthenticated: true,
        loading: false,
        error: null
      }
    });

    render(
      <Provider store={store}>
        <BrowserRouter>
          <Login />
        </BrowserRouter>
      </Provider>
    );

    expect(mockNavigate).toHaveBeenCalledWith('/dashboard');
  });
});