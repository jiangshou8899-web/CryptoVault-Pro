export interface User {
  id: number;
  username: string;
  email: string;
  phone?: string;
  realName?: string;
  avatarUrl?: string;
  bio?: string;
  emailVerified: boolean;
  phoneVerified: boolean;
  kycStatus: 'pending' | 'approved' | 'rejected';
  kycLevel: number;
  userLevelId?: number;
  vipLevel: number;
  membershipStartDate?: string;
  membershipExpireDate?: string;
  totalTradingVolume: number;
  totalTransactions: number;
  accountBalance: number;
  frozenBalance: number;
  twoFaEnabled: boolean;
  referralCode?: string;
  referredById?: number;
  referralCount: number;
  referralRewards: number;
  status: 'active' | 'suspended' | 'frozen' | 'deleted';
  isBanned: boolean;
  banReason?: string;
  banUntil?: string;
  lastLoginAt?: string;
  createdAt: string;
  updatedAt: string;
}

export interface Admin {
  id: number;
  userId: number;
  adminLevel: 'super' | 'admin' | 'moderator' | 'operator';
  permissions?: string;
  totalOperations: number;
  lastOperationAt?: string;
  canApproveKyc: boolean;
  canApprovePayments: boolean;
  canBanUsers: boolean;
  canManageAdmins: boolean;
  canViewAnalytics: boolean;
  department?: string;
  managerId?: number;
  createdAt: string;
  updatedAt: string;
}

export interface UserLevel {
  id: number;
  name: string;
  level: number;
  description?: string;
  minTradingVolume?: number;
  minAccountAgeDays?: number;
  minVerificationLevel?: number;
  dailyWithdrawalLimit?: number;
  dailyTradingLimit?: number;
  transactionFeeDiscount: number;
  prioritySupport: boolean;
  exclusiveFeatures?: string;
  referralBonusRate?: number;
  colorCode?: string;
  iconUrl?: string;
  createdAt: string;
  updatedAt: string;
}

export interface Transaction {
  id: number;
  userId: number;
  transactionType: 'deposit' | 'withdrawal' | 'transfer' | 'trade';
  status: 'pending' | 'completed' | 'failed' | 'cancelled';
  amount: number;
  fee: number;
  currency: string;
  fromAddress?: string;
  toAddress?: string;
  transactionHash?: string;
  processedAt?: string;
  confirmedAt?: string;
  description?: string;
  metadata?: string;
  createdAt: string;
  updatedAt: string;
}

export interface Wallet {
  id: number;
  userId: number;
  currency: string;
  address: string;
  balance: number;
  frozenBalance: number;
  isActive: boolean;
  isPrimary: boolean;
  label?: string;
  description?: string;
  createdAt: string;
  updatedAt: string;
}

export interface Notification {
  id: number;
  userId: number;
  notificationType: 'system' | 'transaction' | 'security' | 'promotion';
  title: string;
  content: string;
  isRead: boolean;
  isImportant: boolean;
  sendEmail: boolean;
  sendSms: boolean;
  sendInApp: boolean;
  sentAt: string;
  readAt?: string;
  createdAt: string;
  updatedAt: string;
}

export interface AuditLog {
  id: number;
  adminId?: number;
  action: string;
  targetUserId?: number;
  changes?: string;
  ipAddress?: string;
  userAgent?: string;
  createdAt: string;
  updatedAt: string;
}

export interface AuthState {
  user: User | null;
  token: string | null;
  refreshToken: string | null;
  isAuthenticated: boolean;
  loading: boolean;
  error: string | null;
}

export interface UserState {
  profile: User | null;
  loading: boolean;
  error: string | null;
}

export interface AdminState {
  stats: any;
  users: User[];
  loading: boolean;
  error: string | null;
}

export interface NotificationState {
  notifications: Notification[];
}