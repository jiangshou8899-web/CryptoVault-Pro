import React from 'react';
import { PortfolioItem } from '../../types';
import { Card } from '../common/Card';
import { formatCurrency } from '../../utils/formatters';

interface PortfolioListProps {
  portfolios: any[];
  onSelectPortfolio: (id: number) => void;
}

export const PortfolioList: React.FC<PortfolioListProps> = ({ 
  portfolios, 
  onSelectPortfolio 
}) => {
  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-gray-800">我的投资组合</h2>
      
      {portfolios.map((portfolio) => (
        <Card 
          key={portfolio.id} 
          className="hover:shadow-md transition-shadow cursor-pointer"
          onClick={() => onSelectPortfolio(portfolio.id)}
        >
          <div className="flex justify-between items-center">
            <div>
              <h3 className="text-lg font-semibold text-gray-800">{portfolio.name}</h3>
              <p className="text-gray-600 text-sm">{portfolio.description}</p>
            </div>
            
            <div className="text-right">
              <p className="text-lg font-bold text-gray-800">
                {formatCurrency(portfolio.total_value || 0)}
              </p>
              <p className={`text-sm ${
                (portfolio.profit_loss_percentage || 0) >= 0 
                  ? 'text-green-600' 
                  : 'text-red-600'
              }`}>
                {(portfolio.profit_loss_percentage || 0) >= 0 ? '+' : ''}
                {portfolio.profit_loss_percentage || 0}%
              </p>
            </div>
          </div>
        </Card>
      ))}
    </div>
  );
};