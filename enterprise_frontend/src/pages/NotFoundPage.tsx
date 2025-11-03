import React from 'react';
import styled from 'styled-components';
import { Link } from 'react-router-dom';

const NotFoundContainer = styled.div`
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  text-align: center;
  padding: 20px;
`;

const ErrorCode = styled.h1`
  font-size: 120px;
  margin: 0;
  font-weight: 700;
  line-height: 1;
  
  @media (max-width: 768px) {
    font-size: 80px;
  }
`;

const Title = styled.h2`
  font-size: 32px;
  margin: 20px 0 10px 0;
  font-weight: 600;
  
  @media (max-width: 768px) {
    font-size: 24px;
  }
`;

const Description = styled.p`
  font-size: 18px;
  margin-bottom: 30px;
  opacity: 0.9;
  max-width: 500px;
  
  @media (max-width: 768px) {
    font-size: 16px;
  }
`;

const HomeLink = styled(Link)`
  padding: 12px 24px;
  background: white;
  color: #667eea;
  text-decoration: none;
  border-radius: 8px;
  font-weight: 600;
  transition: all 0.3s;
  
  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 10px 20px rgba(0, 0, 0, 0.2);
  }
`;

export const NotFoundPage: React.FC = () => {
  return (
    <NotFoundContainer>
      <ErrorCode>404</ErrorCode>
      <Title>页面未找到</Title>
      <Description>
        抱歉，您访问的页面不存在或已被移除。
      </Description>
      <HomeLink to="/">返回首页</HomeLink>
    </NotFoundContainer>
  );
};