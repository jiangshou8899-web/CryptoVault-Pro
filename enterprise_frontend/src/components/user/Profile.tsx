import React, { useState } from 'react';
import styled from 'styled-components';

const ProfileContainer = styled.div`
  background: white;
  border-radius: 12px;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
  padding: 24px;
`;

const ProfileHeader = styled.div`
  display: flex;
  align-items: center;
  margin-bottom: 32px;
  padding-bottom: 24px;
  border-bottom: 1px solid #f3f4f6;
`;

const Avatar = styled.div`
  width: 80px;
  height: 80px;
  border-radius: 50%;
  background: #3b82f6;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 32px;
  font-weight: 600;
  margin-right: 24px;
`;

const UserInfo = styled.div`
  flex: 1;
`;

const UserName = styled.h2`
  margin: 0 0 8px 0;
  color: #1f2937;
  font-size: 24px;
`;

const UserEmail = styled.div`
  color: #6b7280;
  margin-bottom: 8px;
`;

const UserLevel = styled.div`
  display: inline-block;
  padding: 4px 12px;
  background: #eff6ff;
  color: #3b82f6;
  border-radius: 16px;
  font-size: 14px;
  font-weight: 500;
`;

const ProfileForm = styled.form`
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24px;

  @media (max-width: 768px) {
    grid-template-columns: 1fr;
  }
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

const Textarea = styled.textarea`
  padding: 12px 16px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  font-size: 14px;
  min-height: 100px;
  resize: vertical;

  &:focus {
    outline: none;
    border-color: #3b82f6;
    box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
  }
`;

const ButtonGroup = styled.div`
  grid-column: 1 / -1;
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

const CancelButton = styled.button`
  padding: 12px 24px;
  background: white;
  color: #6b7280;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s;

  &:hover {
    background: #f9fafb;
  }
`;

interface ProfileProps {
  user: {
    username: string;
    email: string;
    realName: string;
    phone: string;
    level: string;
    bio: string;
  };
}

export const Profile: React.FC<ProfileProps> = ({ user }) => {
  const [formData, setFormData] = useState({
    realName: user.realName,
    phone: user.phone,
    bio: user.bio
  });

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    console.log('Saving profile:', formData);
    // 实际项目中应调用API保存用户资料
  };

  return (
    <ProfileContainer>
      <ProfileHeader>
        <Avatar>
          {user.username.charAt(0).toUpperCase()}
        </Avatar>
        <UserInfo>
          <UserName>{user.username}</UserName>
          <UserEmail>{user.email}</UserEmail>
          <UserLevel>{user.level}会员</UserLevel>
        </UserInfo>
      </ProfileHeader>

      <ProfileForm onSubmit={handleSubmit}>
        <FormGroup>
          <Label>真实姓名</Label>
          <Input
            type="text"
            name="realName"
            value={formData.realName}
            onChange={handleChange}
          />
        </FormGroup>

        <FormGroup>
          <Label>电话号码</Label>
          <Input
            type="tel"
            name="phone"
            value={formData.phone}
            onChange={handleChange}
          />
        </FormGroup>

        <FormGroup style={{ gridColumn: '1 / -1' }}>
          <Label>个人简介</Label>
          <Textarea
            name="bio"
            value={formData.bio}
            onChange={handleChange}
            placeholder="介绍一下自己..."
          />
        </FormGroup>

        <ButtonGroup>
          <CancelButton type="button">取消</CancelButton>
          <SaveButton type="submit">保存更改</SaveButton>
        </ButtonGroup>
      </ProfileForm>
    </ProfileContainer>
  );
};