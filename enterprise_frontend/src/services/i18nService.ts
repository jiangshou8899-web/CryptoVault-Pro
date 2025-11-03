// 国际化服务
class I18nService {
  private currentLanguage: string = 'zh-CN';
  private fallbackLanguage: string = 'zh-CN';
  private translations: Map<string, Record<string, string>> = new Map();
  private listeners: Function[] = [];
  
  // 支持的语言列表
  private supportedLanguages = [
    { code: 'zh-CN', name: '中文' },
    { code: 'en-US', name: 'English' }
  ];
  
  // 默认翻译内容
  private defaultTranslations = {
    'zh-CN': {
      // 通用
      'welcome': '欢迎',
      'login': '登录',
      'logout': '登出',
      'register': '注册',
      'username': '用户名',
      'email': '邮箱',
      'password': '密码',
      'confirm_password': '确认密码',
      'phone': '电话',
      'submit': '提交',
      'cancel': '取消',
      'save': '保存',
      'edit': '编辑',
      'delete': '删除',
      'close': '关闭',
      'loading': '加载中...',
      'error': '错误',
      'success': '成功',
      
      // 登录页面
      'login_title': '登录',
      'login_subtitle': '企业级加密资产管理平台',
      'username_or_email': '用户名或邮箱',
      'remember_me': '记住我',
      'forgot_password': '忘记密码？',
      'no_account': '还没有账户？',
      'register_now': '立即注册',
      'login_button': '登录',
      'two_fa_code': '双因素认证码',
      
      // 仪表板
      'dashboard': '仪表板',
      'welcome_back': '欢迎回来',
      'account_balance': '账户余额',
      'total_trading_volume': '总交易量',
      'total_transactions': '交易次数',
      'referral_rewards': '推荐奖励',
      'referral_count': '推荐人数',
      'trading_trend': '交易量趋势',
      'asset_allocation': '资产配置',
      
      // 管理员面板
      'admin_panel': '管理员面板',
      'total_users': '总用户数',
      'active_users': '活跃用户',
      'today_registrations': '今日注册',
      'pending_kyc': '待审批KYC',
      'user_management': '用户管理',
      'ban_user': '禁用',
      'approve_kyc': '批准KYC',
      
      // 用户等级
      'bronze': '青铜',
      'silver': '白银',
      'gold': '黄金',
      'platinum': '铂金',
      'diamond': '钻石',
      
      // 状态
      'active': '活跃',
      'suspended': '暂停',
      'frozen': '冻结',
      'deleted': '已删除',
      'pending': '待处理',
      'approved': '已批准',
      'rejected': '已拒绝'
    },
    'en-US': {
      // 通用
      'welcome': 'Welcome',
      'login': 'Login',
      'logout': 'Logout',
      'register': 'Register',
      'username': 'Username',
      'email': 'Email',
      'password': 'Password',
      'confirm_password': 'Confirm Password',
      'phone': 'Phone',
      'submit': 'Submit',
      'cancel': 'Cancel',
      'save': 'Save',
      'edit': 'Edit',
      'delete': 'Delete',
      'close': 'Close',
      'loading': 'Loading...',
      'error': 'Error',
      'success': 'Success',
      
      // 登录页面
      'login_title': 'Login',
      'login_subtitle': 'Enterprise-grade Crypto Asset Management Platform',
      'username_or_email': 'Username or Email',
      'remember_me': 'Remember Me',
      'forgot_password': 'Forgot Password?',
      'no_account': 'No account yet?',
      'register_now': 'Register Now',
      'login_button': 'Login',
      'two_fa_code': 'Two-Factor Authentication Code',
      
      // 仪表板
      'dashboard': 'Dashboard',
      'welcome_back': 'Welcome Back',
      'account_balance': 'Account Balance',
      'total_trading_volume': 'Total Trading Volume',
      'total_transactions': 'Total Transactions',
      'referral_rewards': 'Referral Rewards',
      'referral_count': 'Referral Count',
      'trading_trend': 'Trading Trend',
      'asset_allocation': 'Asset Allocation',
      
      // 管理员面板
      'admin_panel': 'Admin Panel',
      'total_users': 'Total Users',
      'active_users': 'Active Users',
      'today_registrations': 'Today Registrations',
      'pending_kyc': 'Pending KYC',
      'user_management': 'User Management',
      'ban_user': 'Ban',
      'approve_kyc': 'Approve KYC',
      
      // 用户等级
      'bronze': 'Bronze',
      'silver': 'Silver',
      'gold': 'Gold',
      'platinum': 'Platinum',
      'diamond': 'Diamond',
      
      // 状态
      'active': 'Active',
      'suspended': 'Suspended',
      'frozen': 'Frozen',
      'deleted': 'Deleted',
      'pending': 'Pending',
      'approved': 'Approved',
      'rejected': 'Rejected'
    }
  };
  
  // 初始化国际化服务
  init() {
    // 加载默认翻译
    Object.keys(this.defaultTranslations).forEach(lang => {
      this.translations.set(lang, this.defaultTranslations[lang]);
    });
    
    // 从localStorage获取用户语言偏好
    const savedLanguage = localStorage.getItem('language');
    if (savedLanguage && this.isLanguageSupported(savedLanguage)) {
      this.currentLanguage = savedLanguage;
    } else {
      // 根据浏览器语言设置默认语言
      const browserLanguage = navigator.language;
      if (this.isLanguageSupported(browserLanguage)) {
        this.currentLanguage = browserLanguage;
      }
    }
  }
  
  // 检查语言是否支持
  private isLanguageSupported(language: string): boolean {
    return this.supportedLanguages.some(lang => lang.code === language);
  }
  
  // 切换语言
  switchLanguage(language: string) {
    if (this.isLanguageSupported(language)) {
      this.currentLanguage = language;
      localStorage.setItem('language', language);
      this.notifyListeners();
      return true;
    }
    return false;
  }
  
  // 获取当前语言
  getCurrentLanguage(): string {
    return this.currentLanguage;
  }
  
  // 获取支持的语言列表
  getSupportedLanguages(): { code: string; name: string }[] {
    return [...this.supportedLanguages];
  }
  
  // 翻译文本
  t(key: string, params?: Record<string, any>): string {
    // 首先尝试当前语言
    const currentTranslations = this.translations.get(this.currentLanguage);
    if (currentTranslations && currentTranslations[key]) {
      return this.interpolate(currentTranslations[key], params);
    }
    
    // 尝试回退语言
    const fallbackTranslations = this.translations.get(this.fallbackLanguage);
    if (fallbackTranslations && fallbackTranslations[key]) {
      return this.interpolate(fallbackTranslations[key], params);
    }
    
    // 返回键名作为默认值
    return key;
  }
  
  // 插入变量
  private interpolate(template: string, params?: Record<string, any>): string {
    if (!params) return template;
    
    let result = template;
    for (const [key, value] of Object.entries(params)) {
      result = result.replace(new RegExp(`{${key}}`, 'g'), String(value));
    }
    return result;
  }
  
  // 添加翻译
  addTranslations(language: string, translations: Record<string, string>) {
    if (!this.translations.has(language)) {
      this.translations.set(language, {});
    }
    
    const current = this.translations.get(language)!;
    Object.assign(current, translations);
  }
  
  // 添加语言变化监听器
  addListener(callback: Function) {
    this.listeners.push(callback);
  }
  
  // 移除语言变化监听器
  removeListener(callback: Function) {
    const index = this.listeners.indexOf(callback);
    if (index > -1) {
      this.listeners.splice(index, 1);
    }
  }
  
  // 通知监听器语言已变化
  private notifyListeners() {
    this.listeners.forEach(callback => {
      try {
        callback(this.currentLanguage);
      } catch (error) {
        console.error('语言变化监听器执行错误:', error);
      }
    });
  }
  
  // 格式化日期
  formatDate(date: Date | string, options?: Intl.DateTimeFormatOptions): string {
    const dateObj = typeof date === 'string' ? new Date(date) : date;
    return new Intl.DateTimeFormat(this.currentLanguage, options).format(dateObj);
  }
  
  // 格式化数字
  formatNumber(number: number, options?: Intl.NumberFormatOptions): string {
    return new Intl.NumberFormat(this.currentLanguage, options).format(number);
  }
  
  // 格式化货币
  formatCurrency(amount: number, currency: string = 'USD', options?: Intl.NumberFormatOptions): string {
    const formatOptions: Intl.NumberFormatOptions = {
      style: 'currency',
      currency,
      ...options
    };
    return new Intl.NumberFormat(this.currentLanguage, formatOptions).format(amount);
  }
}

// 创建并导出国际化服务实例
export const i18nService = new I18nService();

// 初始化国际化服务
i18nService.init();

// 创建一个方便使用的翻译函数
export const t = (key: string, params?: Record<string, any>): string => {
  return i18nService.t(key, params);
};