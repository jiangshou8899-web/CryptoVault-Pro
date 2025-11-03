import json
import os
from typing import Dict, Any

class I18nManager:
    """国际化管理器"""
    
    def __init__(self, default_language: str = "zh"):
        self.default_language = default_language
        self.translations = {}
        self._load_translations()
    
    def _load_translations(self):
        """加载翻译文件"""
        locales_dir = os.path.join(os.path.dirname(__file__), "..", "locales")
        if not os.path.exists(locales_dir):
            os.makedirs(locales_dir)
            self._create_default_translations(locales_dir)
        
        for filename in os.listdir(locales_dir):
            if filename.endswith(".json"):
                lang_code = filename[:-5]  # 移除.json后缀
                with open(os.path.join(locales_dir, filename), "r", encoding="utf-8") as f:
                    self.translations[lang_code] = json.load(f)
    
    def _create_default_translations(self, locales_dir: str):
        """创建默认翻译文件"""
        # 中文翻译
        zh_translations = {
            "welcome": "欢迎使用CryptoVault Pro",
            "login_success": "登录成功",
            "register_success": "注册成功",
            "invalid_credentials": "无效的凭证",
            "user_not_found": "用户未找到",
            "password_incorrect": "密码不正确",
            "email_already_exists": "邮箱已存在",
            "username_already_exists": "用户名已存在",
            "password_too_short": "密码长度至少8位",
            "password_missing_uppercase": "密码必须包含大写字母",
            "password_missing_lowercase": "密码必须包含小写字母",
            "password_missing_number": "密码必须包含数字",
            "password_missing_special": "密码必须包含特殊字符",
            "user_created": "用户创建成功",
            "profile_updated": "资料更新成功",
            "password_changed": "密码修改成功",
            "wallet_created": "钱包创建成功",
            "transaction_completed": "交易完成",
            "insufficient_balance": "余额不足",
            "invalid_address": "无效的地址",
            "transfer_success": "转账成功",
            "transfer_failed": "转账失败",
            "internal_error": "内部错误",
            "bad_request": "错误的请求",
            "unauthorized": "未授权",
            "forbidden": "禁止访问",
            "not_found": "未找到",
            "method_not_allowed": "方法不被允许",
            "too_many_requests": "请求过于频繁",
            "service_unavailable": "服务不可用"
        }
        
        # 英文翻译
        en_translations = {
            "welcome": "Welcome to CryptoVault Pro",
            "login_success": "Login successful",
            "register_success": "Registration successful",
            "invalid_credentials": "Invalid credentials",
            "user_not_found": "User not found",
            "password_incorrect": "Incorrect password",
            "email_already_exists": "Email already exists",
            "username_already_exists": "Username already exists",
            "password_too_short": "Password must be at least 8 characters long",
            "password_missing_uppercase": "Password must contain uppercase letters",
            "password_missing_lowercase": "Password must contain lowercase letters",
            "password_missing_number": "Password must contain numbers",
            "password_missing_special": "Password must contain special characters",
            "user_created": "User created successfully",
            "profile_updated": "Profile updated successfully",
            "password_changed": "Password changed successfully",
            "wallet_created": "Wallet created successfully",
            "transaction_completed": "Transaction completed",
            "insufficient_balance": "Insufficient balance",
            "invalid_address": "Invalid address",
            "transfer_success": "Transfer successful",
            "transfer_failed": "Transfer failed",
            "internal_error": "Internal error",
            "bad_request": "Bad request",
            "unauthorized": "Unauthorized",
            "forbidden": "Forbidden",
            "not_found": "Not found",
            "method_not_allowed": "Method not allowed",
            "too_many_requests": "Too many requests",
            "service_unavailable": "Service unavailable"
        }
        
        # 保存翻译文件
        with open(os.path.join(locales_dir, "zh.json"), "w", encoding="utf-8") as f:
            json.dump(zh_translations, f, ensure_ascii=False, indent=2)
        
        with open(os.path.join(locales_dir, "en.json"), "w", encoding="utf-8") as f:
            json.dump(en_translations, f, ensure_ascii=False, indent=2)
        
        self.translations["zh"] = zh_translations
        self.translations["en"] = en_translations
    
    def get_text(self, key: str, language: str = None) -> str:
        """获取翻译文本"""
        if language is None:
            language = self.default_language
        
        if language in self.translations and key in self.translations[language]:
            return self.translations[language][key]
        elif self.default_language in self.translations and key in self.translations[self.default_language]:
            return self.translations[self.default_language][key]
        else:
            return key  # 如果没有翻译，返回键名
    
    def get_all_translations(self, language: str = None) -> Dict[str, str]:
        """获取所有翻译"""
        if language is None:
            language = self.default_language
        
        return self.translations.get(language, {})

# 创建全局实例
i18n_manager = I18nManager()