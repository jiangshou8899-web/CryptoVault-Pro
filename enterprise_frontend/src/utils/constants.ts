// 用户状态常量
export const USER_STATUS = {
  ACTIVE: 'active',
  SUSPENDED: 'suspended',
  FROZEN: 'frozen',
  DELETED: 'deleted'
} as const;

// KYC状态常量
export const KYC_STATUS = {
  PENDING: 'pending',
  APPROVED: 'approved',
  REJECTED: 'rejected'
} as const;

// 交易状态常量
export const TRANSACTION_STATUS = {
  PENDING: 'pending',
  COMPLETED: 'completed',
  FAILED: 'failed',
  CANCELLED: 'cancelled'
} as const;

// 交易类型常量
export const TRANSACTION_TYPE = {
  DEPOSIT: 'deposit',
  WITHDRAWAL: 'withdrawal',
  TRANSFER: 'transfer',
  TRADE: 'trade'
} as const;

// 通知类型常量
export const NOTIFICATION_TYPE = {
  SYSTEM: 'system',
  TRANSACTION: 'transaction',
  SECURITY: 'security',
  PROMOTION: 'promotion'
} as const;

// 管理员级别常量
export const ADMIN_LEVEL = {
  SUPER: 'super',
  ADMIN: 'admin',
  MODERATOR: 'moderator',
  OPERATOR: 'operator'
} as const;

// 用户等级常量
export const USER_LEVEL = {
  BRONZE: 0,
  SILVER: 1,
  GOLD: 2,
  PLATINUM: 3,
  DIAMOND: 4
} as const;

// 颜色常量
export const COLORS = {
  PRIMARY: '#3b82f6',
  SECONDARY: '#6b7280',
  SUCCESS: '#10b981',
  DANGER: '#ef4444',
  WARNING: '#f59e0b',
  INFO: '#3b82f6',
  LIGHT: '#f9fafb',
  DARK: '#1f2937'
} as const;

// 分页常量
export const PAGINATION = {
  DEFAULT_PAGE_SIZE: 20,
  PAGE_SIZES: [10, 20, 50, 100]
} as const;

// 本地存储键名常量
export const STORAGE_KEYS = {
  TOKEN: 'token',
  REFRESH_TOKEN: 'refresh_token',
  USER: 'user',
  SETTINGS: 'settings'
} as const;