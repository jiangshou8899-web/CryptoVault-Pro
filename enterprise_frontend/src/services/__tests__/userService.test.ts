import axios from 'axios';
import { userService } from '../userService';

// 模拟axios
jest.mock('axios');
const mockedAxios = axios as jest.Mocked<typeof axios>;

describe('userService', () => {
  beforeEach(() => {
    mockedAxios.get.mockClear();
    mockedAxios.put.mockClear();
    mockedAxios.post.mockClear();
    mockedAxios.delete.mockClear();
  });

  test('getUserProfile sends correct request and returns response', async () => {
    const mockResponse = {
      data: {
        id: 1,
        username: 'testuser',
        email: 'test@example.com',
        vipLevel: 2
      }
    };

    mockedAxios.get.mockResolvedValueOnce(mockResponse);

    const result = await userService.getUserProfile();

    expect(mockedAxios.get).toHaveBeenCalledWith('/users/profile');
    expect(result).toEqual(mockResponse.data);
  });

  test('updateUserProfile sends correct data and returns response', async () => {
    const mockResponse = {
      data: {
        message: 'Profile updated successfully'
      }
    };

    mockedAxios.put.mockResolvedValueOnce(mockResponse);

    const profileData = { realName: 'Test User', phone: '+1234567890' };
    const result = await userService.updateUserProfile(profileData);

    expect(mockedAxios.put).toHaveBeenCalledWith('/users/profile', profileData);
    expect(result).toEqual(mockResponse.data);
  });

  test('changePassword sends correct data and returns response', async () => {
    const mockResponse = {
      data: {
        message: 'Password changed successfully'
      }
    };

    mockedAxios.put.mockResolvedValueOnce(mockResponse);

    const passwordData = {
      currentPassword: 'oldpassword',
      newPassword: 'newpassword123'
    };
    const result = await userService.changePassword(passwordData);

    expect(mockedAxios.put).toHaveBeenCalledWith('/users/change-password', passwordData);
    expect(result).toEqual(mockResponse.data);
  });

  test('getUserTransactions sends correct request and returns response', async () => {
    const mockResponse = {
      data: {
        items: [],
        meta: {
          currentPage: 1,
          pageSize: 20,
          totalItems: 0,
          totalPages: 0
        }
      }
    };

    mockedAxios.get.mockResolvedValueOnce(mockResponse);

    const result = await userService.getUserTransactions(1, 20);

    expect(mockedAxios.get).toHaveBeenCalledWith('/users/transactions?page=1&page_size=20');
    expect(result).toEqual(mockResponse.data);
  });

  test('getUserWallets sends correct request and returns response', async () => {
    const mockResponse = {
      data: {
        wallets: []
      }
    };

    mockedAxios.get.mockResolvedValueOnce(mockResponse);

    const result = await userService.getUserWallets();

    expect(mockedAxios.get).toHaveBeenCalledWith('/users/wallets');
    expect(result).toEqual(mockResponse.data);
  });
});