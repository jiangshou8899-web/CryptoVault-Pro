// 安全服务
class SecurityService {
  // CSRF令牌
  private csrfToken: string | null = null;
  
  // 初始化安全服务
  init() {
    // 从meta标签获取CSRF令牌
    const metaToken = document.querySelector('meta[name="csrf-token"]');
    if (metaToken) {
      this.csrfToken = metaToken.getAttribute('content');
    }
    
    // 设置安全头部
    this.setSecurityHeaders();
  }
  
  // 设置安全头部
  private setSecurityHeaders() {
    // 这些头部通常由服务器设置，但在客户端也可以进行一些安全配置
    // 例如，确保所有链接都在安全上下文中打开
    this.enforceSecureLinks();
  }
  
  // 强制安全链接
  private enforceSecureLinks() {
    // 监听所有链接点击事件
    document.addEventListener('click', (event) => {
      const target = event.target as HTMLElement;
      const link = target.closest('a');
      
      if (link) {
        const href = link.getAttribute('href');
        const targetAttr = link.getAttribute('target');
        
        // 确保外部链接在新窗口中打开，并设置安全属性
        if (href && this.isExternalLink(href)) {
          if (!targetAttr || targetAttr === '_self') {
            link.setAttribute('target', '_blank');
          }
          link.setAttribute('rel', 'noopener noreferrer');
        }
      }
    });
  }
  
  // 检查是否为外部链接
  private isExternalLink(url: string): boolean {
    try {
      const currentDomain = window.location.hostname;
      const urlObj = new URL(url, window.location.origin);
      return urlObj.hostname !== currentDomain;
    } catch (e) {
      // 如果URL解析失败，假设它是外部链接
      return true;
    }
  }
  
  // 获取CSRF令牌
  getCSRFToken(): string | null {
    return this.csrfToken;
  }
  
  // 设置CSRF令牌
  setCSRFToken(token: string) {
    this.csrfToken = token;
  }
  
  // 获取安全请求头
  getSecurityHeaders(): Record<string, string> {
    const headers: Record<string, string> = {};
    
    if (this.csrfToken) {
      headers['X-CSRF-Token'] = this.csrfToken;
    }
    
    // 添加其他安全头部
    headers['X-Content-Type-Options'] = 'nosniff';
    headers['X-Frame-Options'] = 'DENY';
    headers['X-XSS-Protection'] = '1; mode=block';
    
    return headers;
  }
  
  // 清理用户输入
  sanitizeInput(input: string): string {
    // 移除潜在的危险字符
    return input
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#x27;')
      .replace(/\//g, '&#x2F;');
  }
  
  // 验证邮箱格式
  validateEmail(email: string): boolean {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
  }
  
  // 验证密码强度
  validatePassword(password: string): { isValid: boolean; errors: string[] } {
    const errors: string[] = [];
    
    if (password.length < 8) {
      errors.push('密码至少8个字符');
    }
    
    if (!/[A-Z]/.test(password)) {
      errors.push('密码必须包含大写字母');
    }
    
    if (!/[a-z]/.test(password)) {
      errors.push('密码必须包含小写字母');
    }
    
    if (!/\d/.test(password)) {
      errors.push('密码必须包含数字');
    }
    
    if (!/[!@#$%^&*]/.test(password)) {
      errors.push('密码必须包含特殊字符 (!@#$%^&*)');
    }
    
    return {
      isValid: errors.length === 0,
      errors
    };
  }
  
  // 生成随机字符串
  generateRandomString(length: number = 32): string {
    const array = new Uint8Array(length);
    window.crypto.getRandomValues(array);
    return Array.from(array, byte => byte.toString(16).padStart(2, '0')).join('');
  }
  
  // 安全存储敏感数据
  secureStore(key: string, data: string, ttl?: number) {
    try {
      const item = {
        data,
        timestamp: Date.now(),
        expires: ttl ? Date.now() + ttl : null
      };
      
      localStorage.setItem(key, JSON.stringify(item));
    } catch (error) {
      console.error('安全存储失败:', error);
    }
  }
  
  // 安全获取存储数据
  secureRetrieve(key: string): string | null {
    try {
      const itemStr = localStorage.getItem(key);
      if (!itemStr) return null;
      
      const item = JSON.parse(itemStr);
      
      // 检查是否过期
      if (item.expires && Date.now() > item.expires) {
        localStorage.removeItem(key);
        return null;
      }
      
      return item.data;
    } catch (error) {
      console.error('安全获取存储数据失败:', error);
      return null;
    }
  }
  
  // 安全清除存储数据
  secureClear(key: string) {
    localStorage.removeItem(key);
  }
  
  // 检测不安全的环境
  detectInsecureEnvironment(): string[] {
    const issues: string[] = [];
    
    // 检查是否在HTTPS环境下
    if (window.location.protocol !== 'https:' && window.location.hostname !== 'localhost') {
      issues.push('未使用HTTPS协议');
    }
    
    // 检查是否在iframe中运行
    if (window.self !== window.top) {
      issues.push('在iframe中运行');
    }
    
    return issues;
  }
  
  // 报告安全问题
  reportSecurityIssue(issue: string, details?: any) {
    console.warn('安全问题:', issue, details);
    
    // 在生产环境中，应该将安全问题发送到安全监控服务
    if (process.env.NODE_ENV === 'production') {
      // sendSecurityReport({ issue, details, timestamp: new Date().toISOString() });
    }
  }
}

// 创建并导出安全服务实例
export const securityService = new SecurityService();

// 初始化安全服务
securityService.init();