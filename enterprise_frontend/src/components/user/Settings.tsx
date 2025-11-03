import React, { useState } from 'react';
import styled from 'styled-components';

const SettingsContainer = styled.div`
  background: white;
  border-radius: 12px;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
  padding: 24px;
`;

const Section = styled.div`
  margin-bottom: 32px;
  padding-bottom: 24px;
  border-bottom: 1px solid #f3f4f6;

  &:last-child {
    border-bottom: none;
    margin-bottom: 0;
    padding-bottom: 0;
  }
`;

const SectionTitle = styled.h3`
  margin: 0 0 16px 0;
  color: #1f2937;
  font-size: 18px;
`;

const FormGroup = styled.div`
  margin-bottom: 20px;
  display: flex;
  flex-direction: column;
`;

const Label = styled.label`
  font-weight: 600;
  color: #374151;
  margin-bottom: 8px;
  font-size: 14px;
  display: flex;
  justify-content: space-between;
  align-items: center;
`;

const ToggleLabel = styled.span`
  font-weight: normal;
  color: #6b7280;
`;

const Toggle = styled.label`
  position: relative;
  display: inline-block;
  width: 50px;
  height: 24px;
`;

const ToggleInput = styled.input`
  opacity: 0;
  width: 0;
  height: 0;

  &:checked + span {
    background-color: #3b82f6;
  }

  &:checked + span:before {
    transform: translateX(26px);
  }
`;

const ToggleSlider = styled.span`
  position: absolute;
  cursor: pointer;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: #ccc;
  transition: .4s;
  border-radius: 24px;

  &:before {
    position: absolute;
    content: "";
    height: 16px;
    width: 16px;
    left: 4px;
    bottom: 4px;
    background-color: white;
    transition: .4s;
    border-radius: 50%;
  }
`;

const Input = styled.input`
  padding: 12px 16px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  font-size: 14px;

  &:focus {
    outline: none;
    border-color: #3b82f6;
    box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
  }
`;

const Select = styled.select`
  padding: 12px 16px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  font-size: 14px;
  background: white;

  &:focus {
    outline: none;
    border-color: #3b82f6;
    box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
  }
`;

const ButtonGroup = styled.div`
  display: flex;
  gap: 12px;
  justify-content: flex-end;
`;

const SaveButton = styled.button`
  padding: 12px 24px;
  background: #3b82f6;
  color: white;
  border: none;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s;

  &:hover {
    background: #2563eb;
  }
`;

const ChangePasswordButton = styled.button`
  padding: 12px 24px;
  background: white;
  color: #3b82f6;
  border: 1px solid #3b82f6;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s;

  &:hover {
    background: #eff6ff;
  }
`;

export const Settings: React.FC = () => {
  const [settings, setSettings] = useState({
    twoFactorAuth: true,
    emailNotifications: true,
    smsNotifications: false,
    language: 'zh-CN',
    timezone: 'Asia/Shanghai',
    currentPassword: '',
    newPassword: '',
    confirmPassword: ''
  });

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    const { name, value, type } = e.target;
    const checked = type === 'checkbox' ? (e.target as HTMLInputElement).checked : undefined;
    
    setSettings(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value
    }));
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    console.log('Saving settings:', settings);
    // 实际项目中应调用API保存设置
  };

  const handlePasswordChange = (e: React.FormEvent) => {
    e.preventDefault();
    console.log('Changing password:', {
      currentPassword: settings.currentPassword,
      newPassword: settings.newPassword
    });
    // 实际项目中应调用API更改密码
  };

  return (
    <SettingsContainer>
      <form onSubmit={handleSubmit}>
        <Section>
          <SectionTitle>安全设置</SectionTitle>
          
          <FormGroup>
            <Label>
              <span>双因素认证</span>
              <ToggleLabel>已启用</ToggleLabel>
            </Label>
            <Toggle>
              <ToggleInput
                type="checkbox"
                name="twoFactorAuth"
                checked={settings.twoFactorAuth}
                onChange={handleChange}
              />
              <ToggleSlider />
            </Toggle>
          </FormGroup>
        </Section>

        <Section>
          <SectionTitle>通知设置</SectionTitle>
          
          <FormGroup>
            <Label>
              <span>邮件通知</span>
              <ToggleLabel>已启用</ToggleLabel>
            </Label>
            <Toggle>
              <ToggleInput
                type="checkbox"
                name="emailNotifications"
                checked={settings.emailNotifications}
                onChange={handleChange}
              />
              <ToggleSlider />
            </Toggle>
          </FormGroup>
          
          <FormGroup>
            <Label>
              <span>短信通知</span>
              <ToggleLabel>已禁用</ToggleLabel>
            </Label>
            <Toggle>
              <ToggleInput
                type="checkbox"
                name="smsNotifications"
                checked={settings.smsNotifications}
                onChange={handleChange}
              />
              <ToggleSlider />
            </Toggle>
          </FormGroup>
        </Section>

        <Section>
          <SectionTitle>偏好设置</SectionTitle>
          
          <FormGroup>
            <Label>语言</Label>
            <Select
              name="language"
              value={settings.language}
              onChange={handleChange}
            >
              <option value="zh-CN">中文 (简体)</option>
              <option value="en-US">English (US)</option>
            </Select>
          </FormGroup>
          
          <FormGroup>
            <Label>时区</Label>
            <Select
              name="timezone"
              value={settings.timezone}
              onChange={handleChange}
            >
              <option value="Asia/Shanghai">Asia/Shanghai (GMT+8)</option>
              <option value="America/New_York">America/New_York (GMT-5)</option>
              <option value="Europe/London">Europe/London (GMT+0)</option>
            </Select>
          </FormGroup>
        </Section>

        <ButtonGroup>
          <SaveButton type="submit">保存设置</SaveButton>
        </ButtonGroup>
      </form>

      <Section>
        <SectionTitle>更改密码</SectionTitle>
        <form onSubmit={handlePasswordChange}>
          <FormGroup>
            <Label>当前密码</Label>
            <Input
              type="password"
              name="currentPassword"
              value={settings.currentPassword}
              onChange={handleChange}
              placeholder="输入当前密码"
            />
          </FormGroup>
          
          <FormGroup>
            <Label>新密码</Label>
            <Input
              type="password"
              name="newPassword"
              value={settings.newPassword}
              onChange={handleChange}
              placeholder="输入新密码"
            />
          </FormGroup>
          
          <FormGroup>
            <Label>确认新密码</Label>
            <Input
              type="password"
              name="confirmPassword"
              value={settings.confirmPassword}
              onChange={handleChange}
              placeholder="再次输入新密码"
            />
          </FormGroup>
          
          <ButtonGroup>
            <ChangePasswordButton type="submit">更改密码</ChangePasswordButton>
          </ButtonGroup>
        </form>
      </Section>
    </SettingsContainer>
  );
};