import { createSlice, createAsyncThunk, PayloadAction } from '@reduxjs/toolkit';
import { marketService } from '../services/marketService';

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

interface MarketState {
  tokens: Token[];
  loading: boolean;
  error: string | null;
}

const initialState: MarketState = {
  tokens: [],
  loading: false,
  error: null
};

export const fetchMarketData = createAsyncThunk(
  'market/fetchMarketData',
  async (_, { rejectWithValue }) => {
    try {
      const data = await marketService.getMarketData();
      return data;
    } catch (error: any) {
      return rejectWithValue(error.message || '获取市场数据失败');
    }
  }
);

const marketSlice = createSlice({
  name: 'market',
  initialState,
  reducers: {},
  extraReducers: (builder) => {
    builder
      .addCase(fetchMarketData.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchMarketData.fulfilled, (state, action: PayloadAction<Token[]>) => {
        state.loading = false;
        state.tokens = action.payload;
      })
      .addCase(fetchMarketData.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload as string;
      });
  }
});

export default marketSlice.reducer;