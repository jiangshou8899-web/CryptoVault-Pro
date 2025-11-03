import { formatters } from '../formatters';

describe('formatters', () => {
  describe('formatCurrency', () => {
    test('formats currency correctly', () => {
      expect(formatters.formatCurrency(1000)).toBe('$1,000.00');
      expect(formatters.formatCurrency(1000.50)).toBe('$1,000.50');
      expect(formatters.formatCurrency(1000000)).toBe('$1,000,000.00');
    });
  });

  describe('formatDate', () => {
    test('formats date correctly', () => {
      const date = new Date('2023-01-01T12:00:00Z');
      expect(formatters.formatDate(date)).toBe('2023/01/01 20:00:00');
    });
  });

  describe('formatNumber', () => {
    test('formats numbers correctly', () => {
      expect(formatters.formatNumber(1000)).toBe('1.00K');
      expect(formatters.formatNumber(1000000)).toBe('1.00M');
      expect(formatters.formatNumber(500)).toBe('500');
    });
  });

  describe('formatPercentage', () => {
    test('formats percentages correctly', () => {
      expect(formatters.formatPercentage(0.1)).toBe('10.00%');
      expect(formatters.formatPercentage(0.1234)).toBe('12.34%');
      expect(formatters.formatPercentage(1)).toBe('100.00%');
    });
  });

  describe('maskSensitiveInfo', () => {
    test('masks email correctly', () => {
      expect(formatters.maskSensitiveInfo('test@example.com', 'email')).toBe('t**t@example.com');
      expect(formatters.maskSensitiveInfo('a@b.com', 'email')).toBe('*@b.com');
    });

    test('masks phone correctly', () => {
      expect(formatters.maskSensitiveInfo('+1234567890', 'phone')).toBe('+12*******90');
      expect(formatters.maskSensitiveInfo('1234567', 'phone')).toBe('1234567');
    });

    test('masks ID correctly', () => {
      expect(formatters.maskSensitiveInfo('123456789', 'id')).toBe('1*******9');
      expect(formatters.maskSensitiveInfo('12345', 'id')).toBe('1***5');
    });
  });

  describe('formatTransactionStatus', () => {
    test('formats transaction status correctly', () => {
      expect(formatters.formatTransactionStatus('pending')).toBe('待处理');
      expect(formatters.formatTransactionStatus('completed')).toBe('已完成');
      expect(formatters.formatTransactionStatus('failed')).toBe('失败');
      expect(formatters.formatTransactionStatus('cancelled')).toBe('已取消');
      expect(formatters.formatTransactionStatus('unknown')).toBe('unknown');
    });
  });

  describe('formatUserStatus', () => {
    test('formats user status correctly', () => {
      expect(formatters.formatUserStatus('active')).toBe('活跃');
      expect(formatters.formatUserStatus('suspended')).toBe('暂停');
      expect(formatters.formatUserStatus('frozen')).toBe('冻结');
      expect(formatters.formatUserStatus('deleted')).toBe('已删除');
      expect(formatters.formatUserStatus('unknown')).toBe('unknown');
    });
  });
});