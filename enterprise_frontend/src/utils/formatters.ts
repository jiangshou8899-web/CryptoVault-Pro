export const formatters = {
  // 格式化货币
  formatCurrency(amount: number, currency: string = 'USD'): string {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: currency,
      minimumFractionDigits: 2,
      maximumFractionDigits: 2
    }).format(amount);
  },

  // 格式化日期
  formatDate(date: string | Date, options?: Intl.DateTimeFormatOptions): string {
    const dateObj = typeof date === 'string' ? new Date(date) : date;
    
    return new Intl.DateTimeFormat('zh-CN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
      ...options
    }).format(dateObj);
  },

  // 格式化大数字
  formatNumber(num: number): string {
    if (num >= 1000000) {
      return (num / 1000000).toFixed(2) + 'M';
    }
    if (num >= 1000) {
      return (num / 1000).toFixed(2) + 'K';
    }
    return num.toString();
  },

  // 格式化百分比
  formatPercentage(value: number, decimals: number = 2): string {
    return (value * 100).toFixed(decimals) + '%';
  },

  // 隐藏敏感信息
  maskSensitiveInfo(text: string, type: 'email' | 'phone' | 'id'): string {
    switch (type) {
      case 'email':
        const [local, domain] = text.split('@');
        if (local.length <= 2) {
          return '*@' + domain;
        }
        return local[0] + '*'.repeat(local.length - 2) + local.slice(-1) + '@' + domain;
      
      case 'phone':
        if (text.length < 10) return text;
        return text.slice(0, 3) + '*'.repeat(text.length - 5) + text.slice(-2);
      
      case 'id':
        if (text.length < 8) return text;
        return text[0] + '*'.repeat(text.length - 2) + text.slice(-1);
      
      default:
        return text;
    }
  },

  // 格式化交易状态
  formatTransactionStatus(status: string): string {
    const statusMap: Record<string, string> = {
      'pending': '待处理',
      'completed': '已完成',
      'failed': '失败',
      'cancelled': '已取消'
    };
    
    return statusMap[status.toLowerCase()] || status;
  },

  // 格式化用户状态
  formatUserStatus(status: string): string {
    const statusMap: Record<string, string> = {
      'active': '活跃',
      'suspended': '暂停',
      'frozen': '冻结',
      'deleted': '已删除'
    };
    
    return statusMap[status.toLowerCase()] || status;
  }
};