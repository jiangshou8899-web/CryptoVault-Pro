import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import styled from 'styled-components';

const ForgotPasswordContainer = styled.div`
  display: flex;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
`;

const LeftPanel = styled.div`
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  color: white;
  padding: 40px;
  text-align: center;

  @media (max-width: 768px) {
    display: none;
  }
`;

const RightPanel = styled.div`
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
  background: #f8fafc;
  padding: 40px;
`;

const ForgotPasswordForm = styled.form`
  width: 100%;
  max-width: 400px;
  margin: 0 auto;
`;

const FormGroup = styled.div`
  margin-bottom: 20px;
  display: flex;
  flex-direction: column;
`;

const Label = styled.label`
  font-weight: 600;
  color: #1f2937;
  margin-bottom: 8px;
  font-size: 14px;
`;

const Input = styled.input`
  padding: 12px 16px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  font-size: 14px;
  transition: all 0.3s;

  &:focus {
    outline: none;
    border-color: #3b82f6;
    box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
  }

  &::placeholder {
    color: #9ca3af;
  }
`;

const SubmitButton = styled.button`
  width: 100%;
  padding: 12px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
  margin-top: 20px;

  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 10px 20px rgba(102, 126, 234, 0.4);
  }

  &:active {
    transform: translateY(0);
  }

  &:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }
`;

const SuccessMessage = styled.div`
  padding: 12px;
  background-color: #d1fae5;
  color: #065f46;
  border-radius: 8px;
  margin-bottom: 20px;
  font-size: 14px;
`;

const ErrorMessage = styled.div`
  padding: 12px;
  background-color: #fee2e2;
  color: #991b1b;
  border-radius: 8px;
  margin-bottom: 20px;
  font-size: 14px;
`;

const LoginLink = styled.p`
  text-align: center;
  margin-top: 20px;
  color: #6b7280;

  a {
    color: #3b82f6;
    text-decoration: none;
    font-weight: 600;

    &:hover {
      text-decoration: underline;
    }
  }
`;

export const ForgotPassword: React.FC = () => {
  const [email, setEmail] = useState('');
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    try {
      // 模拟发送密码重置邮件
      await new Promise(resolve => setTimeout(resolve, 1000));
      setSuccess(true);
    } catch (err: any) {
      setError(err.message || '发送失败，请稍后重试');
    } finally {
      setLoading(false);
    }
  };

  return (
    <ForgotPasswordContainer>
      <LeftPanel>
        <h1 style={{ fontSize: '48px', marginBottom: '20px' }}>CryptoVault Pro</h1>
        <p style={{ fontSize: '18px', opacity: 0.9, maxWidth: '300px' }}>
          企业级加密资产管理平台
        </p>
        <p style={{ fontSize: '14px', opacity: 0.8, marginTop: '20px' }}>
          安全 • 高效 • 专业
        </p>
      </LeftPanel>

      <RightPanel>
        <ForgotPasswordForm onSubmit={handleSubmit}>
          <h2 style={{ marginBottom: '30px', color: '#1f2937', fontSize: '28px' }}>
            忘记密码
          </h2>

          {success ? (
            <SuccessMessage>
              密码重置链接已发送至您的邮箱，请查收。
            </SuccessMessage>
          ) : (
            <>
              {error && (
                <ErrorMessage>
                  {error}
                </ErrorMessage>
              )}

              <FormGroup>
                <Label>邮箱地址</Label>
                <Input
                  type="email"
                  placeholder="输入注册时使用的邮箱"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  required
                />
              </FormGroup>

              <SubmitButton type="submit" disabled={loading}>
                {loading ? '发送中...' : '发送重置链接'}
              </SubmitButton>
            </>
          )}

          <LoginLink>
            <Link to="/login">返回登录</Link>
          </LoginLink>
        </ForgotPasswordForm>
      </RightPanel>
    </ForgotPasswordContainer>
  );
};