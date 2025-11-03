// 错误类型枚举
export enum ErrorType {
  NETWORK_ERROR = 'NETWORK_ERROR',
  AUTH_ERROR = 'AUTH_ERROR',
  VALIDATION_ERROR = 'VALIDATION_ERROR',
  SERVER_ERROR = 'SERVER_ERROR',
  UNKNOWN_ERROR = 'UNKNOWN_ERROR'
}

// 自定义错误类
export class AppError extends Error {
  constructor(
    public type: ErrorType,
    message: string,
    public statusCode?: number,
    public details?: any
  ) {
    super(message);
    this.name = 'AppError';
  }
}

// 错误处理服务
class ErrorHandler {
  // 处理API错误
  handleApiError(error: any): AppError {
    if (error.response) {
      // 服务器响应错误
      const { status, data } = error.response;
      
      switch (status) {
        case 400:
          return new AppError(
            ErrorType.VALIDATION_ERROR,
            data.detail || '请求参数错误',
            status,
            data
          );
        case 401:
          return new AppError(
            ErrorType.AUTH_ERROR,
            data.detail || '未授权访问',
            status
          );
        case 403:
          return new AppError(
            ErrorType.AUTH_ERROR,
            data.detail || '权限不足',
            status
          );
        case 404:
          return new AppError(
            ErrorType.UNKNOWN_ERROR,
            data.detail || '请求的资源不存在',
            status
          );
        case 500:
          return new AppError(
            ErrorType.SERVER_ERROR,
            data.detail || '服务器内部错误',
            status
          );
        default:
          return new AppError(
            ErrorType.UNKNOWN_ERROR,
            data.detail || `服务器错误 (${status})`,
            status
          );
      }
    } else if (error.request) {
      // 网络错误
      return new AppError(
        ErrorType.NETWORK_ERROR,
        '网络连接失败，请检查网络设置',
        undefined,
        error.request
      );
    } else {
      // 其他错误
      return new AppError(
        ErrorType.UNKNOWN_ERROR,
        error.message || '未知错误',
        undefined,
        error
      );
    }
  }
  
  // 记录错误日志
  logError(error: AppError | Error, context?: string) {
    const timestamp = new Date().toISOString();
    
    const errorInfo = {
      timestamp,
      context,
      name: error.name,
      message: error.message,
      stack: error.stack
    };
    
    // 在生产环境中，可以将错误发送到日志服务
    if (process.env.NODE_ENV === 'development') {
      console.error('应用错误:', errorInfo);
    } else {
      // 生产环境错误上报逻辑
      // sendErrorToLoggingService(errorInfo);
    }
  }
  
  // 显示用户友好的错误消息
  showUserFriendlyMessage(error: AppError): string {
    switch (error.type) {
      case ErrorType.NETWORK_ERROR:
        return '网络连接失败，请检查网络设置后重试';
      case ErrorType.AUTH_ERROR:
        return '身份验证失败，请重新登录';
      case ErrorType.VALIDATION_ERROR:
        return error.message || '输入信息有误，请检查后重试';
      case ErrorType.SERVER_ERROR:
        return '服务器暂时不可用，请稍后重试';
      default:
        return '操作失败，请稍后重试';
    }
  }
  
  // 全局错误处理
  setupGlobalErrorHandling() {
    // 捕获未处理的Promise拒绝
    window.addEventListener('unhandledrejection', (event) => {
      const error = this.handleApiError(event.reason);
      this.logError(error, 'Unhandled Promise Rejection');
      // 阻止默认的浏览器行为
      event.preventDefault();
    });
    
    // 捕获未处理的JavaScript错误
    window.addEventListener('error', (event) => {
      const error = new AppError(
        ErrorType.UNKNOWN_ERROR,
        event.error?.message || 'JavaScript执行错误',
        undefined,
        {
          filename: event.filename,
          lineno: event.lineno,
          colno: event.colno
        }
      );
      this.logError(error, 'Unhandled JavaScript Error');
    });
  }
}

// 创建并导出错误处理服务实例
export const errorHandler = new ErrorHandler();

// 初始化全局错误处理
errorHandler.setupGlobalErrorHandling();