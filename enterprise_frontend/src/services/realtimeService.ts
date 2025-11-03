// 模拟实时数据服务
class RealtimeService {
  private listeners: Map<string, Function[]> = new Map();
  private ws: WebSocket | null = null;
  private reconnectAttempts: number = 0;
  private maxReconnectAttempts: number = 5;
  private reconnectInterval: number = 3000;

  // 连接到WebSocket服务器
  connect(url: string) {
    try {
      this.ws = new WebSocket(url);
      
      this.ws.onopen = () => {
        console.log('WebSocket连接已建立');
        this.reconnectAttempts = 0;
        this.emit('connected');
      };
      
      this.ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        this.handleMessage(data);
      };
      
      this.ws.onclose = () => {
        console.log('WebSocket连接已关闭');
        this.emit('disconnected');
        this.reconnect(url);
      };
      
      this.ws.onerror = (error) => {
        console.error('WebSocket错误:', error);
        this.emit('error', error);
      };
    } catch (error) {
      console.error('WebSocket连接失败:', error);
      this.emit('error', error);
    }
  }
  
  // 处理接收到的消息
  private handleMessage(data: any) {
    switch (data.type) {
      case 'user_update':
        this.emit('user_update', data.payload);
        break;
      case 'dashboard_update':
        this.emit('dashboard_update', data.payload);
        break;
      case 'admin_notification':
        this.emit('admin_notification', data.payload);
        break;
      default:
        console.warn('未知消息类型:', data.type);
    }
  }
  
  // 重新连接
  private reconnect(url: string) {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++;
      console.log(`尝试重新连接 (${this.reconnectAttempts}/${this.maxReconnectAttempts})...`);
      
      setTimeout(() => {
        this.connect(url);
      }, this.reconnectInterval);
    } else {
      console.error('达到最大重连次数，停止重连');
      this.emit('reconnect_failed');
    }
  }
  
  // 发送消息
  send(data: any) {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(data));
    } else {
      console.warn('WebSocket未连接，无法发送消息');
    }
  }
  
  // 添加事件监听器
  on(event: string, callback: Function) {
    if (!this.listeners.has(event)) {
      this.listeners.set(event, []);
    }
    this.listeners.get(event)?.push(callback);
  }
  
  // 移除事件监听器
  off(event: string, callback: Function) {
    const listeners = this.listeners.get(event);
    if (listeners) {
      const index = listeners.indexOf(callback);
      if (index > -1) {
        listeners.splice(index, 1);
      }
    }
  }
  
  // 触发事件
  private emit(event: string, data?: any) {
    const listeners = this.listeners.get(event);
    if (listeners) {
      listeners.forEach(callback => {
        try {
          callback(data);
        } catch (error) {
          console.error('事件回调执行错误:', error);
        }
      });
    }
  }
  
  // 断开连接
  disconnect() {
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
    this.listeners.clear();
  }
}

// 创建并导出实时服务实例
export const realtimeService = new RealtimeService();

// 模拟数据更新函数
export const simulateDataUpdates = () => {
  // 模拟定期更新仪表板数据
  setInterval(() => {
    const mockData = {
      type: 'dashboard_update',
      payload: {
        stats: {
          account_balance: Math.random() * 100000,
          total_trading_volume: Math.random() * 10000000,
          total_transactions: Math.floor(Math.random() * 1000),
          referral_rewards: Math.random() * 10000,
          referral_count: Math.floor(Math.random() * 100)
        }
      }
    };
    realtimeService.emit('dashboard_update', mockData.payload);
  }, 10000); // 每10秒更新一次
  
  // 模拟用户更新
  setInterval(() => {
    const mockData = {
      type: 'user_update',
      payload: {
        last_login_at: new Date().toISOString()
      }
    };
    realtimeService.emit('user_update', mockData.payload);
  }, 30000); // 每30秒更新一次
};