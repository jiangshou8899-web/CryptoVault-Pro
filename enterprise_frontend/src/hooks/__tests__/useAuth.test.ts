import { renderHook, act } from '@testing-library/react';
import { useDispatch, useSelector } from 'react-redux';
import { useAuth } from '../useAuth';

// 模拟react-redux
jest.mock('react-redux', () => ({
  ...jest.requireActual('react-redux'),
  useDispatch: jest.fn(),
  useSelector: jest.fn(),
}));

describe('useAuth Hook', () => {
  const mockDispatch = jest.fn();
  const mockState = {
    auth: {
      user: null,
      token: null,
      isAuthenticated: false,
      loading: false,
      error: null,
    },
  };

  beforeEach(() => {
    (useDispatch as jest.Mock).mockReturnValue(mockDispatch);
    (useSelector as jest.Mock).mockImplementation((selector) => selector(mockState));
  });

  afterEach(() => {
    jest.clearAllMocks();
  });

  test('returns initial state', () => {
    const { result } = renderHook(() => useAuth());

    expect(result.current.user).toBeNull();
    expect(result.current.token).toBeNull();
    expect(result.current.isAuthenticated).toBe(false);
    expect(result.current.loading).toBe(false);
    expect(result.current.error).toBeNull();
    expect(result.current.isInitialized).toBe(false);
  });

  test('calls login function', async () => {
    const { result } = renderHook(() => useAuth());
    mockDispatch.mockResolvedValue({});

    const credentials = { username: 'testuser', password: 'password123' };

    await act(async () => {
      const response = await result.current.login(credentials);
      expect(response.success).toBe(true);
    });

    expect(mockDispatch).toHaveBeenCalled();
  });

  test('calls logout function', () => {
    const { result } = renderHook(() => useAuth());

    act(() => {
      result.current.logout();
    });

    expect(mockDispatch).toHaveBeenCalled();
  });
});