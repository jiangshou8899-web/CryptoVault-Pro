import { renderHook, act } from '@testing-library/react';
import { useDispatch, useSelector } from 'react-redux';
import { useAdmin } from '../useAdmin';

// 模拟react-redux
jest.mock('react-redux', () => ({
  ...jest.requireActual('react-redux'),
  useDispatch: jest.fn(),
  useSelector: jest.fn(),
}));

describe('useAdmin Hook', () => {
  const mockDispatch = jest.fn();
  const mockState = {
    admin: {
      stats: {},
      users: [],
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
    const { result } = renderHook(() => useAdmin());

    expect(result.current.stats).toEqual({});
    expect(result.current.users).toEqual([]);
    expect(result.current.loading).toBe(false);
    expect(result.current.error).toBeNull();
  });

  test('calls loadAdminStats function', async () => {
    const { result } = renderHook(() => useAdmin());
    mockDispatch.mockResolvedValue({});

    await act(async () => {
      const response = await result.current.loadAdminStats();
      expect(response.success).toBe(true);
    });

    expect(mockDispatch).toHaveBeenCalled();
  });

  test('calls loadUserList function', async () => {
    const { result } = renderHook(() => useAdmin());
    mockDispatch.mockResolvedValue({});

    await act(async () => {
      const response = await result.current.loadUserList();
      expect(response.success).toBe(true);
    });

    expect(mockDispatch).toHaveBeenCalled();
  });

  test('calls changeUserStatus function', async () => {
    const { result } = renderHook(() => useAdmin());
    mockDispatch.mockResolvedValue({});

    const statusData = { userId: 1, status: 'active' };

    await act(async () => {
      const response = await result.current.changeUserStatus(statusData);
      expect(response.success).toBe(true);
    });

    expect(mockDispatch).toHaveBeenCalled();
  });
});