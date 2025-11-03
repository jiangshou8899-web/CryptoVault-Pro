import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Optional
from app.core.config import settings

class EmailService:
    """邮件服务"""
    
    def __init__(self):
        self.smtp_host = settings.SMTP_HOST
        self.smtp_port = settings.SMTP_PORT
        self.smtp_user = settings.SMTP_USER
        self.smtp_password = settings.SMTP_PASSWORD
        self.email_from = settings.EMAIL_FROM
    
    def send_email(self, to_emails: List[str], subject: str, body: str, 
                   html_body: Optional[str] = None) -> bool:
        """发送邮件"""
        try:
            # 创建邮件对象
            msg = MIMEMultipart('alternative')
            msg['From'] = self.email_from
            msg['To'] = ', '.join(to_emails)
            msg['Subject'] = subject
            
            # 添加文本内容
            text_part = MIMEText(body, 'plain')
            msg.attach(text_part)
            
            # 添加HTML内容（如果有）
            if html_body:
                html_part = MIMEText(html_body, 'html')
                msg.attach(html_part)
            
            # 连接SMTP服务器并发送邮件
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)
            
            return True
        except Exception as e:
            print(f"发送邮件失败: {e}")
            return False
    
    def send_verification_email(self, to_email: str, verification_code: str) -> bool:
        """发送验证邮件"""
        subject = "邮箱验证 - CryptoVault Pro"
        body = f"""
        您好！
        
        感谢您注册CryptoVault Pro。请使用以下验证码完成邮箱验证：
        
        验证码：{verification_code}
        
        该验证码将在30分钟后过期。
        
        如果您没有注册CryptoVault Pro，请忽略此邮件。
        
        此致，
        CryptoVault Pro团队
        """
        
        return self.send_email([to_email], subject, body)
    
    def send_password_reset_email(self, to_email: str, reset_token: str) -> bool:
        """发送密码重置邮件"""
        subject = "密码重置 - CryptoVault Pro"
        body = f"""
        您好！
        
        您请求重置CryptoVault Pro账户的密码。请点击以下链接重置密码：
        
        https://cryptovault.pro/reset-password?token={reset_token}
        
        如果您没有请求密码重置，请忽略此邮件。
        
        此链接将在1小时内过期。
        
        此致，
        CryptoVault Pro团队
        """
        
        return self.send_email([to_email], subject, body)
    
    def send_notification_email(self, to_email: str, notification_title: str, 
                              notification_content: str) -> bool:
        """发送通知邮件"""
        subject = f"通知 - {notification_title}"
        body = f"""
        您好！
        
        您收到一条新的通知：
        
        {notification_title}
        
        {notification_content}
        
        请登录您的CryptoVault Pro账户查看详细信息。
        
        此致，
        CryptoVault Pro团队
        """
        
        return self.send_email([to_email], subject, body)

# 创建邮件服务实例
email_service = EmailService()