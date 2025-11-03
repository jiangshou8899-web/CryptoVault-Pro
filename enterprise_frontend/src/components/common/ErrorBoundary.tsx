import React from 'react';
import styled from 'styled-components';

const ErrorContainer = styled.div`
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 400px;
  padding: 24px;
  text-align: center;
`;

const ErrorTitle = styled.h2`
  color: #ef4444;
  margin-bottom: 16px;
`;

const ErrorMessage = styled.p`
  color: #6b7280;
  margin-bottom: 24px;
  max-width: 500px;
`;

const RetryButton = styled.button`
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

interface ErrorBoundaryProps {
  children: React.ReactNode;
}

interface ErrorBoundaryState {
  hasError: boolean;
  error?: Error;
}

export class ErrorBoundary extends React.Component<ErrorBoundaryProps, ErrorBoundaryState> {
  constructor(props: ErrorBoundaryProps) {
    super(props);
    this.state = { hasError: false };
  }

  static getDerivedStateFromError(error: Error): ErrorBoundaryState {
    return { hasError: true, error };
  }

  componentDidCatch(error: Error, errorInfo: React.ErrorInfo) {
    console.error('Error caught by boundary:', error, errorInfo);
  }

  handleRetry = () => {
    this.setState({ hasError: false, error: undefined });
  };

  render() {
    if (this.state.hasError) {
      return (
        <ErrorContainer>
          <ErrorTitle>出错了</ErrorTitle>
          <ErrorMessage>
            {this.state.error?.message || '发生未知错误'}
          </ErrorMessage>
          <RetryButton onClick={this.handleRetry}>
            重试
          </RetryButton>
        </ErrorContainer>
      );
    }

    return this.props.children;
  }
}