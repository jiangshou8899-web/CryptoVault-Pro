import React from 'react';
import styled from 'styled-components';

interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  error?: string;
  fullWidth?: boolean;
  icon?: React.ReactNode;
}

const InputContainer = styled.div<{ fullWidth?: boolean }>`
  display: flex;
  flex-direction: column;
  width: ${({ fullWidth }) => fullWidth ? '100%' : 'auto'};
`;

const Label = styled.label`
  font-weight: 600;
  color: #374151;
  margin-bottom: 8px;
  font-size: 14px;
`;

const InputWrapper = styled.div<{ hasError?: boolean; hasIcon?: boolean }>`
  position: relative;
  display: flex;
  align-items: center;

  ${({ hasIcon }) => hasIcon && `
    input {
      padding-left: 40px;
    }
  `}

  ${({ hasError }) => hasError && `
    input {
      border-color: #ef4444;
    }
  `}
`;

const StyledInput = styled.input`
  width: 100%;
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

const IconWrapper = styled.div`
  position: absolute;
  left: 12px;
  color: #9ca3af;
  display: flex;
  align-items: center;
  justify-content: center;
`;

const ErrorText = styled.div`
  color: #ef4444;
  font-size: 12px;
  margin-top: 6px;
`;

export const Input: React.FC<InputProps> = ({
  label,
  error,
  fullWidth,
  icon,
  ...props
}) => {
  return (
    <InputContainer fullWidth={fullWidth}>
      {label && <Label>{label}</Label>}
      <InputWrapper hasError={!!error} hasIcon={!!icon}>
        {icon && <IconWrapper>{icon}</IconWrapper>}
        <StyledInput {...props} />
      </InputWrapper>
      {error && <ErrorText>{error}</ErrorText>}
    </InputContainer>
  );
};