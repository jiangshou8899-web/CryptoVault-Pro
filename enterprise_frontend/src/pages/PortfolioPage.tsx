import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useDispatch, useSelector } from 'react-redux';
import { PortfolioList } from '../components/portfolio/PortfolioList';
import { PortfolioChart } from '../components/portfolio/PortfolioChart';
import { PortfolioForm } from '../components/portfolio/PortfolioForm';
import { Watchlist } from '../components/portfolio/Watchlist';
import { Button } from '../components/common/Button';
import { Card } from '../components/common/Card';
import { RootState, AppDispatch } from '../store';
import { fetchPortfolios, createPortfolio } from '../store/portfolioSlice';

export const PortfolioPage: React.FC = () => {
  const navigate = useNavigate();
  const dispatch = useDispatch<AppDispatch>();
  const { portfolios, loading, error } = useSelector((state: RootState) => state.portfolio);
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [selectedPortfolio, setSelectedPortfolio] = useState<number | null>(null);

  useEffect(() => {
    dispatch(fetchPortfolios());
  }, [dispatch]);

  const handleCreatePortfolio = (data: any) => {
    dispatch(createPortfolio(data));
    setShowCreateForm(false);
  };

  if (loading) {
    return <div className="flex justify-center items-center h-64">加载中...</div>;
  }

  if (error) {
    return <div className="text-red-500 text-center py-8">错误: {error}</div>;
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="flex justify-between items-center mb-8">
        <h1 className="text-3xl font-bold text-gray-800">投资组合</h1>
        <Button 
          onClick={() => setShowCreateForm(true)}
          className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg"
        >
          创建投资组合
        </Button>
      </div>

      {showCreateForm && (
        <Card className="mb-8">
          <h2 className="text-xl font-semibold mb-4">创建新投资组合</h2>
          <PortfolioForm 
            onSubmit={handleCreatePortfolio}
            onCancel={() => setShowCreateForm(false)}
          />
        </Card>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2">
          {portfolios.length > 0 ? (
            <>
              <PortfolioChart portfolioId={selectedPortfolio || portfolios[0].id} />
              <PortfolioList 
                portfolios={portfolios}
                onSelectPortfolio={setSelectedPortfolio}
              />
            </>
          ) : (
            <Card className="text-center py-12">
              <h3 className="text-xl font-medium text-gray-700 mb-4">还没有投资组合</h3>
              <p className="text-gray-500 mb-6">创建您的第一个投资组合来开始跟踪您的资产</p>
              <Button 
                onClick={() => setShowCreateForm(true)}
                className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-3 rounded-lg"
              >
                创建投资组合
              </Button>
            </Card>
          )}
        </div>
        
        <div>
          <Watchlist />
        </div>
      </div>
    </div>
  );
};