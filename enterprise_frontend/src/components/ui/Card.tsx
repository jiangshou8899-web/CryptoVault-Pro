import React from 'react';
import styled from 'styled-components';

interface CardProps extends React.HTMLAttributes<HTMLDivElement> {
  variant?: 'default' | 'outlined' | 'elevated';
  hoverable?: boolean;
}

const StyledCard = styled.div<{ variant: 'default' | 'outlined' | 'elevated'; hoverable?: boolean }>`
  background: #ffffff;
  border-radius: 12px;
  overflow: hidden;
  
  ${({ variant }) => {
    switch (variant) {
      case 'outlined':
        return `
          border: 1px solid #e5e7eb;
          background: #ffffff;
        `;
      case 'elevated':
        return `
          box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
          background: #ffffff;
        `;
      default: // default
        return `
          background: #f9fafb;
        `;
    }
  }}
  
  ${({ hoverable }) => hoverable && `
    transition: all 0.2s ease-in-out;
    
    &:hover {
      transform: translateY(-2px);
      box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
    }
  `}
`;

const CardHeader = styled.div`
  padding: 20px 24px 12px;
  border-bottom: 1px solid #e5e7eb;
  
  h3 {
    margin: 0;
    font-size: 18px;
    font-weight: 600;
    color: #1f2937;
  }
  
  p {
    margin: 4px 0 0;
    font-size: 14px;
    color: #6b7280;
  }
`;

const CardContent = styled.div`
  padding: 20px 24px;
`;

const CardFooter = styled.div`
  padding: 12px 24px 20px;
  border-top: 1px solid #e5e7eb;
`;

export const Card: React.FC<CardProps> & {
  Header: typeof CardHeader;
  Content: typeof CardContent;
  Footer: typeof CardFooter;
} = ({ children, variant = 'default', hoverable, ...props }) => {
  return (
    <StyledCard variant={variant} hoverable={hoverable} {...props}>
      {children}
    </StyledCard>
  );
};

Card.Header = CardHeader;
Card.Content = CardContent;
Card.Footer = CardFooter;