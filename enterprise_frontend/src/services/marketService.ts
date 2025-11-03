import { api } from './api';

interface Token {
  id: number;
  name: string;
  symbol: string;
  price_usd: number;
  price_change_24h: number;
  market_cap: number;
  volume_24h: number;
  logo_url?: string;
}

class MarketService {
  async getMarketData(): Promise<Token[]> {
    try {
      const response = await api.get('/market/tokens');
      return response.data;
    } catch (error) {
      console.error('获取市场数据失败:', error);
      throw error;
    }
  }

  async getTokenPriceHistory(tokenId: number, days: number = 30): Promise<any[]> {
    try {
      const response = await api.get(`/market/tokens/${tokenId}/price-history?days=${days}`);
      return response.data;
    } catch (error) {
      console.error('获取价格历史失败:', error);
      throw error;
    }
  }

  async getMarketOverview(): Promise<any> {
    try {
      const response = await api.get('/market/overview');
      return response.data;
    } catch (error) {
      console.error('获取市场概览失败:', error);
      throw error;
    }
  }

  async getTrendingTokens(limit: number = 10): Promise<Token[]> {
    try {
      const response = await api.get(`/market/trending?limit=${limit}`);
      return response.data;
    } catch (error) {
      console.error('获取热门代币失败:', error);
      throw error;
    }
  }
}

export const marketService = new MarketService();