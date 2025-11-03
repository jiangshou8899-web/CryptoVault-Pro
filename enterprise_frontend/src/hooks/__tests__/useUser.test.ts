import { renderHook, act } from '@testing-library/react';
import { useDispatch, useSelector } from 'react-redux';
import { useUser } from '../useUser';

// 模拟react-redux
jest.mock('react-redux', () => ({
  ...jest.requireActual('react-redux'),
  useDispatch: jest.fn(),
  useSelector: jest.fn(),
}));

describe('useUser Hook', () => {
  const mockDispatch = jest.fn();
  const mockState = {
    user: {
      profile: null,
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
    const { result } = renderHook(() => useUser());

    expect(result.current.profile).toBeNull();
    expect(result.current.loading).toBe(false);
    expect(result.current.error).toBeNull();
  });

  test('calls loadUserProfile function', async () => {
    const { result } = renderHook(() => useUser());
    mockDispatch.mockResolvedValue({});

    await act(async () => {
      const response = await result.current.loadUserProfile();
      expect(response.success).toBe(true);
    });

    expect(mockDispatch).toHaveBeenCalled();
  });

  test('calls updateProfile function', async () => {
    const { result } = renderHook(() => useUser());
    mockDispatch.mockResolvedValue({});

    const profileData = { realName: 'Test User', phone: '+1234567890' };

    await act(async () => {
      const response = await result.current.updateProfile(profileData);
      expect(response.success).toBe(true);
    });

    expect(mockDispatch).toHaveBeenCalled();
  });
});