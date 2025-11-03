import React from 'react';
import styled from 'styled-components';

const FooterContainer = styled.footer`
  background: white;
  border-top: 1px solid #f3f4f6;
  padding: 24px;
  margin-top: 40px;
`;

const FooterContent = styled.div`
  max-width: 1200px;
  margin: 0 auto;
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 24px;

  @media (max-width: 768px) {
    flex-direction: column;
    text-align: center;
  }
`;

const FooterLinks = styled.div`
  display: flex;
  gap: 24px;

  @media (max-width: 768px) {
    flex-wrap: wrap;
    justify-content: center;
  }
`;

const FooterLink = styled.a`
  color: #6b7280;
  text-decoration: none;
  font-size: 14px;
  transition: color 0.2s;

  &:hover {
    color: #3b82f6;
  }
`;

const Copyright = styled.div`
  color: #9ca3af;
  font-size: 14px;
`;

export const Footer: React.FC = () => {
  return (
    <FooterContainer>
      <FooterContent>
        <div>
          <FooterLinks>
            <FooterLink href="#">服务条款</FooterLink>
            <FooterLink href="#">隐私政策</FooterLink>
            <FooterLink href="#">帮助中心</FooterLink>
            <FooterLink href="#">联系我们</FooterLink>
          </FooterLinks>
        </div>
        
        <Copyright>
          © 2023 CryptoVault Pro. 保留所有权利。
        </Copyright>
      </FooterContent>
    </FooterContainer>
  );
};