import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import styled from 'styled-components';
import { useDispatch } from 'react-redux';
import { register } from '../../store/authSlice';

const RegisterContainer = styled.div`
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

const RegisterForm = styled.form`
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

export const Register: React.FC = () => {
  const [formData, setFormData] = useState({
    username: '',
    email: '',
    password: '',
    confirm_password: '',
    phone: '',
    referral_code: ''
  });

  const dispatch = useDispatch();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    try {
      // @ts-ignore
      await dispatch(register(formData)).unwrap();
      navigate('/login');
    } catch (err: any) {
      setError(err.message || '注册失败');
    } finally {
      setLoading(false);
    }
  };

  return (
    <RegisterContainer>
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
        <RegisterForm onSubmit={handleSubmit}>
          <h2 style={{ marginBottom: '30px', color: '#1f2937', fontSize: '28px' }}>
            注册账户
          </h2>

          {error && (
            <ErrorMessage>
              {error}
            </ErrorMessage>
          )}

          <FormGroup>
            <Label>用户名</Label>
            <Input
              type="text"
              placeholder="输入用户名"
              value={formData.username}
              onChange={(e) => setFormData({...formData, username: e.target.value})}
              required
            />
          </FormGroup>

          <FormGroup>
            <Label>邮箱</Label>
            <Input
              type="email"
              placeholder="输入邮箱"
              value={formData.email}
              onChange={(e) => setFormData({...formData, email: e.target.value})}
              required
            />
          </FormGroup>

          <FormGroup>
            <Label>密码</Label>
            <Input
              type="password"
              placeholder="输入密码"
              value={formData.password}
              onChange={(e) => setFormData({...formData, password: e.target.value})}
              required
            />
          </FormGroup>

          <FormGroup>
            <Label>确认密码</Label>
            <Input
              type="password"
              placeholder="再次输入密码"
              value={formData.confirm_password}
              onChange={(e) => setFormData({...formData, confirm_password: e.target.value})}
              required
            />
          </FormGroup>

          <FormGroup>
            <Label>电话号码（可选）</Label>
            <Input
              type="tel"
              placeholder="输入电话号码"
              value={formData.phone}
              onChange={(e) => setFormData({...formData, phone: e.target.value})}
            />
          </FormGroup>

          <FormGroup>
            <Label>推荐码（可选）</Label>
            <Input
              type="text"
              placeholder="输入推荐码"
              value={formData.referral_code}
              onChange={(e) => setFormData({...formData, referral_code: e.target.value})}
            />
          </FormGroup>

          <SubmitButton type="submit" disabled={loading}>
            {loading ? '注册中...' : '注册'}
          </SubmitButton>

          <LoginLink>
            已有账户？ <Link to="/login">立即登录</Link>
          </LoginLink>
        </RegisterForm>
      </RightPanel>
    </RegisterContainer>
  );
};