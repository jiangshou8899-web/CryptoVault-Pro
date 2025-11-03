import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useDispatch, useSelector } from 'react-redux';
import { login, selectAuthLoading, selectAuthError } from '../store/authSlice';
import styled from 'styled-components';

const LoginContainer = styled.div`
  display: flex;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  
  @media (max-width: 768px) {
    flex-direction: column;
  }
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
`;

const RightPanel = styled.div`
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
  background: #f8fafc;
  padding: 40px;
`;

const LoginForm = styled.form`
  width: 100%;
  max-width: 400px;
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

const SignupLink = styled.p`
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

export const Login: React.FC = () => {
  const [formData, setFormData] = useState({
    username_or_email: '',
    password: '',
    remember_me: false,
    two_fa_code: ''
  });
  
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const loading = useSelector(selectAuthLoading);
  const error = useSelector(selectAuthError);
  
  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    // Dispatch login action
    const resultAction: any = await dispatch(login(formData) as any);
    
    if (login.fulfilled.match(resultAction)) {
      navigate('/dashboard');
    }
  };
  
  return (
    <LoginContainer>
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
        <LoginForm onSubmit={handleSubmit}>
          <h2 style={{ marginBottom: '30px', color: '#1f2937', fontSize: '28px' }}>
            登录
          </h2>
          
          {error && (
            <ErrorMessage>
              {error}
            </ErrorMessage>
          )}
          
          <FormGroup>
            <Label>用户名或邮箱</Label>
            <Input
              type="text"
              placeholder="输入用户名或邮箱"
              value={formData.username_or_email}
              onChange={(e) => setFormData({...formData, username_or_email: e.target.value})}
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
          
          {requiresTwoFA && (
            <FormGroup>
              <Label>双因素认证码</Label>
              <Input
                type="text"
                placeholder="输入6位验证码"
                value={formData.two_fa_code}
                onChange={(e) => setFormData({...formData, two_fa_code: e.target.value})}
                maxLength={6}
              />
            </FormGroup>
          )}
          
          <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: '15px' }}>
            <label style={{ display: 'flex', alignItems: 'center', cursor: 'pointer' }}>
              <input
                type="checkbox"
                checked={formData.remember_me}
                onChange={(e) => setFormData({...formData, remember_me: e.target.checked})}
                style={{ marginRight: '8px' }}
              />
              <span style={{ fontSize: '14px', color: '#6b7280' }}>记住我</span>
            </label>
            <a href="/forgot-password" style={{ fontSize: '14px', color: '#3b82f6', textDecoration: 'none' }}>
              忘记密码？
            </a>
          </div>
          
          <SubmitButton type="submit" disabled={loading}>
            {loading ? '登录中...' : '登录'}
          </SubmitButton>
          
          <SignupLink>
            还没有账户？ <a href="/register">立即注册</a>
          </SignupLink>
        </LoginForm>
      </RightPanel>
    </LoginContainer>
  );
};