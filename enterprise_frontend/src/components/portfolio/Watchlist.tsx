import React, { useState } from 'react';
import { Card } from '../common/Card';
import { Button } from '../common/Button';

export const Watchlist: React.FC = () => {
  const [watchlists] = useState([
    { id: 1, name: '默认自选', isDefault: true },
    { id: 2, name: 'DeFi代币', isDefault: false },
    { id: 3, name: 'NFT相关', isDefault: false }
  ]);

  return (
    <Card className="bg-gray-50">
      <div className="flex justify-between items-center mb-4">
        <h3 className="text-lg font-semibold text-gray-800">自选列表</h3>
        <Button className="text-blue-600 hover:text-blue-800 text-sm">
          + 添加
        </Button>
      </div>

      <div className="space-y-2">
        {watchlists.map((watchlist) => (
          <div 
            key={watchlist.id}
            className="flex items-center justify-between p-3 hover:bg-white rounded-lg cursor-pointer"
          >
            <span className="text-gray-700">
              {watchlist.name}
              {watchlist.isDefault && (
                <span className="ml-2 text-xs bg-blue-100 text-blue-800 px-2 py-1 rounded">
                  默认
                </span>
              )}
            </span>
            <span className="text-gray-500 text-sm">5个项目</span>
          </div>
        ))}
      </div>

      <div className="mt-6">
        <h4 className="font-medium text-gray-800 mb-3">热门代币</h4>
        <div className="space-y-3">
          {[
            { symbol: 'BTC', name: 'Bitcoin', price: 25000.00, change: 2.5 },
            { symbol: 'ETH', name: 'Ethereum', price: 1800.00, change: 1.2 },
            { symbol: 'BNB', name: 'Binance Coin', price: 300.00, change: -0.8 }
          ].map((token, index) => (
            <div key={index} className="flex justify-between items-center p-2 hover:bg-white rounded">
              <div>
                <div className="font-medium text-gray-800">{token.symbol}</div>
                <div className="text-sm text-gray-600">{token.name}</div>
              </div>
              <div className="text-right">
                <div className="font-medium text-gray-800">${token.price.toLocaleString()}</div>
                <div className={`text-sm ${token.change >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                  {token.change >= 0 ? '+' : ''}{token.change}%
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </Card>
  );
};