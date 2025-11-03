import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import styled from 'styled-components';

const TwoFactorContainer = styled.div`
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

const TwoFactorForm = styled.form`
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
  text-align: center;
  letter-spacing: 5px;
  font-size: 24px;

  &:focus {
    outline: none;
    border-color: #3b82f6;
    box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
  }

  &::placeholder {
    color: #9ca3af;
    letter-spacing: normal;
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

const ErrorMessage = styled.div`
  padding: 12px;
  background-color: #fee2e2;
  color: #991b1b;
  border-radius: 8px;
  margin-bottom: 20px;
  font-size: 14px;
  text-align: center;
`;

const InfoText = styled.p`
  text-align: center;
  color: #6b7280;
  margin-bottom: 20px;
  font-size: 14px;
`;

export const TwoFactorAuth: React.FC = () => {
  const [code, setCode] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    try {
      // 模拟验证2FA代码
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      if (code === '123456') {
        // 验证成功，跳转到仪表板
        navigate('/dashboard');
      } else {
        throw new Error('验证码错误');
      }
    } catch (err: any) {
      setError(err.message || '验证失败');
    } finally {
      setLoading(false);
    }
  };

  return (
    <TwoFactorContainer>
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
        <TwoFactorForm onSubmit={handleSubmit}>
          <h2 style={{ marginBottom: '30px', color: '#1f2937', fontSize: '28px' }}>
            双因素认证
          </h2>

          <InfoText>
            请输入您身份验证应用中的6位验证码
          </InfoText>

          {error && (
            <ErrorMessage>
              {error}
            </ErrorMessage>
          )}

          <FormGroup>
            <Label>验证码</Label>
            <Input
              type="text"
              placeholder="- - - - - -"
              value={code}
              onChange={(e) => setCode(e.target.value.replace(/\D/g, '').slice(0, 6))}
              maxLength={6}
              required
            />
          </FormGroup>

          <SubmitButton type="submit" disabled={loading || code.length !== 6}>
            {loading ? '验证中...' : '验证'}
          </SubmitButton>
        </TwoFactorForm>
      </RightPanel>
    </TwoFactorContainer>
  );
};