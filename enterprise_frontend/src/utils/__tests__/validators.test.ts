import { validators } from '../validators';

describe('validators', () => {
  describe('validateEmail', () => {
    test('returns true for valid emails', () => {
      expect(validators.validateEmail('test@example.com')).toBe(true);
      expect(validators.validateEmail('user.name@domain.co.uk')).toBe(true);
      expect(validators.validateEmail('user+tag@example.org')).toBe(true);
    });

    test('returns false for invalid emails', () => {
      expect(validators.validateEmail('invalid.email')).toBe(false);
      expect(validators.validateEmail('test@')).toBe(false);
      expect(validators.validateEmail('@example.com')).toBe(false);
      expect(validators.validateEmail('test@@example.com')).toBe(false);
    });
  });

  describe('validateUsername', () => {
    test('returns true for valid usernames', () => {
      expect(validators.validateUsername('testuser')).toBe(true);
      expect(validators.validateUsername('test_user_123')).toBe(true);
      expect(validators.validateUsername('user123')).toBe(true);
    });

    test('returns false for invalid usernames', () => {
      expect(validators.validateUsername('ab')).toBe(false); // too short
      expect(validators.validateUsername('a'.repeat(21))).toBe(false); // too long
      expect(validators.validateUsername('test-user')).toBe(false); // invalid character
      expect(validators.validateUsername('test user')).toBe(false); // space
    });
  });

  describe('validatePassword', () => {
    test('returns true for valid passwords', () => {
      expect(validators.validatePassword('Password123!')).toBe(true);
      expect(validators.validatePassword('MySecure@Password1')).toBe(true);
    });

    test('returns false for invalid passwords', () => {
      expect(validators.validatePassword('password')).toBe(false); // no uppercase, number, special char
      expect(validators.validatePassword('PASSWORD123')).toBe(false); // no lowercase, special char
      expect(validators.validatePassword('Password')).toBe(false); // no number, special char
      expect(validators.validatePassword('Pass123!')).toBe(false); // less than 8 characters
    });
  });

  describe('validatePhone', () => {
    test('returns true for valid phone numbers', () => {
      expect(validators.validatePhone('+1234567890')).toBe(true);
      expect(validators.validatePhone('+12345678901')).toBe(true);
      expect(validators.validatePhone('1234567890')).toBe(true);
    });

    test('returns false for invalid phone numbers', () => {
      expect(validators.validatePhone('invalid')).toBe(false);
      expect(validators.validatePhone('+')).toBe(false);
      expect(validators.validatePhone('123')).toBe(false);
    });
  });

  describe('validateAmount', () => {
    test('returns true for valid amounts', () => {
      expect(validators.validateAmount('100')).toBe(true);
      expect(validators.validateAmount('100.50')).toBe(true);
      expect(validators.validateAmount('0.00000001')).toBe(true);
    });

    test('returns false for invalid amounts', () => {
      expect(validators.validateAmount('-100')).toBe(false);
      expect(validators.validateAmount('invalid')).toBe(false);
      expect(validators.validateAmount('100.123456789')).toBe(false); // too many decimals
    });
  });
});