export const validators = {
  // 验证邮箱格式
  validateEmail(email: string): boolean {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(email);
  },

  // 验证用户名格式（3-20个字符，只能包含字母、数字、下划线）
  validateUsername(username: string): boolean {
    const re = /^[a-zA-Z0-9_]{3,20}$/;
    return re.test(username);
  },

  // 验证密码强度（至少8位，包含大小写字母、数字和特殊字符）
  validatePassword(password: string): boolean {
    if (password.length < 8) return false;
    
    const hasUpperCase = /[A-Z]/.test(password);
    const hasLowerCase = /[a-z]/.test(password);
    const hasNumbers = /\d/.test(password);
    const hasSpecialChar = /[!@#$%^&*(),.?":{}|<>]/.test(password);
    
    return hasUpperCase && hasLowerCase && hasNumbers && hasSpecialChar;
  },

  // 验证电话号码格式
  validatePhone(phone: string): boolean {
    const re = /^\+?[1-9]\d{1,14}$/;
    return re.test(phone);
  },

  // 验证身份证号码格式（简化版）
  validateIdNumber(idNumber: string): boolean {
    // 这里只是一个简化示例，实际应用中需要更复杂的验证逻辑
    return idNumber.length >= 8 && idNumber.length <= 20;
  },

  // 验证金额格式
  validateAmount(amount: string): boolean {
    const re = /^\d+(\.\d{1,8})?$/;
    return re.test(amount) && parseFloat(amount) > 0;
  },

  // 验证URL格式
  validateUrl(url: string): boolean {
    try {
      new URL(url);
      return true;
    } catch (_) {
      return false;
    }
  }
};