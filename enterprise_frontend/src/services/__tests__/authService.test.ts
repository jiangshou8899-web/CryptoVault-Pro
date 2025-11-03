import axios from 'axios';
import { authService } from '../authService';

// 模拟axios
jest.mock('axios');
const mockedAxios = axios as jest.Mocked<typeof axios>;

describe('authService', () => {
  beforeEach(() => {
    mockedAxios.post.mockClear();
    mockedAxios.get.mockClear();
  });

  test('login sends correct data and returns response', async () => {
    const mockResponse = {
      data: {
        token: 'test-token',
        refreshToken: 'test-refresh-token',
        user: { id: 1, username: 'testuser' }
      }
    };

    mockedAxios.post.mockResolvedValueOnce(mockResponse);

    const credentials = { username: 'testuser', password: 'password123' };
    const result = await authService.login(credentials);

    expect(mockedAxios.post).toHaveBeenCalledWith('/auth/login', credentials);
    expect(result).toEqual(mockResponse.data);
  });

  test('register sends correct data and returns response', async () => {
    const mockResponse = {
      data: {
        message: 'User registered successfully'
      }
    };

    mockedAxios.post.mockResolvedValueOnce(mockResponse);

    const registerData = {
      username: 'newuser',
      email: 'newuser@example.com',
      password: 'password123'
    };
    const result = await authService.register(registerData);

    expect(mockedAxios.post).toHaveBeenCalledWith('/auth/register', registerData);
    expect(result).toEqual(mockResponse.data);
  });

  test('refreshToken sends correct data and returns response', async () => {
    const mockResponse = {
      data: {
        token: 'new-token',
        refreshToken: 'new-refresh-token',
        user: { id: 1, username: 'testuser' }
      }
    };

    mockedAxios.post.mockResolvedValueOnce(mockResponse);

    const refreshToken = 'old-refresh-token';
    const result = await authService.refreshToken(refreshToken);

    expect(mockedAxios.post).toHaveBeenCalledWith('/auth/refresh', { refresh_token: refreshToken });
    expect(result).toEqual(mockResponse.data);
  });

  test('logout sends correct request', async () => {
    mockedAxios.post.mockResolvedValueOnce({});

    await authService.logout();

    expect(mockedAxios.post).toHaveBeenCalledWith('/auth/logout');
  });

  test('forgotPassword sends correct data and returns response', async () => {
    const mockResponse = {
      data: {
        message: 'Password reset email sent'
      }
    };

    mockedAxios.post.mockResolvedValueOnce(mockResponse);

    const email = 'test@example.com';
    const result = await authService.forgotPassword(email);

    expect(mockedAxios.post).toHaveBeenCalledWith('/auth/forgot-password', { email });
    expect(result).toEqual(mockResponse.data);
  });
});