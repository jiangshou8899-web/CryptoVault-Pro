import { useDispatch, useSelector } from 'react-redux';
import { RootState } from '../store';
import { addNotification, removeNotification } from '../store/notificationSlice';
import { v4 as uuidv4 } from 'uuid';

type NotificationType = 'success' | 'error' | 'warning' | 'info';

interface NotificationOptions {
  type?: NotificationType;
  duration?: number;
}

export const useNotification = () => {
  const dispatch = useDispatch();
  const notifications = useSelector((state: RootState) => state.notifications);

  const showNotification = (
    message: string,
    options: NotificationOptions = {}
  ) => {
    const id = uuidv4();
    const notification = {
      id,
      message,
      type: options.type || 'info',
      duration: options.duration || 3000
    };

    // @ts-ignore
    dispatch(addNotification(notification));

    // 自动移除通知
    if (options.duration !== 0) {
      setTimeout(() => {
        // @ts-ignore
        dispatch(removeNotification(id));
      }, options.duration || 3000);
    }

    return id;
  };

  const hideNotification = (id: string) => {
    // @ts-ignore
    dispatch(removeNotification(id));
  };

  const showSuccess = (message: string, duration?: number) => {
    return showNotification(message, { type: 'success', duration });
  };

  const showError = (message: string, duration?: number) => {
    return showNotification(message, { type: 'error', duration });
  };

  const showWarning = (message: string, duration?: number) => {
    return showNotification(message, { type: 'warning', duration });
  };

  const showInfo = (message: string, duration?: number) => {
    return showNotification(message, { type: 'info', duration });
  };

  return {
    notifications,
    showNotification,
    hideNotification,
    showSuccess,
    showError,
    showWarning,
    showInfo
  };
};