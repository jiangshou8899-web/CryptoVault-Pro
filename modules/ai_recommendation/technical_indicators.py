"""
完整的技术指标计算模块
实现RSI、MACD、布林带、SMA、EMA、ATR、OBV等指标
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime

from utils.logger import logger


@dataclass
class BollingerBands:
    """布林带数据"""
    upper: float
    middle: float
    lower: float
    bandwidth: float
    position: str  # "upper", "middle", "lower"


@dataclass
class MACD:
    """MACD数据"""
    macd_line: float
    signal_line: float
    histogram: float
    trend: str  # "bullish", "bearish", "neutral"


@dataclass
class SupportResistance:
    """支撑阻力位"""
    support_levels: List[float]
    resistance_levels: List[float]
    current_support: Optional[float]
    current_resistance: Optional[float]


class TechnicalIndicators:
    """技术指标计算器"""
    
    def __init__(self):
        self.min_periods = 200  # 计算指标所需的最小数据点数
    
    def calculate_rsi(self, prices: pd.Series, period: int = 14) -> pd.Series:
        """计算RSI指标"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period, min_periods=1).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period, min_periods=1).mean()
        
        rs = gain / (loss + 1e-10)  # 避免除零
        rsi = 100 - (100 / (1 + rs))
        
        return rsi.fillna(50)  # 填充NaN为中性值50
    
    def calculate_macd(
        self,
        prices: pd.Series,
        fast_period: int = 12,
        slow_period: int = 26,
        signal_period: int = 9
    ) -> Dict[str, any]:
        """计算MACD指标"""
        ema_fast = self.calculate_ema(prices, fast_period)
        ema_slow = self.calculate_ema(prices, slow_period)
        
        macd_line = ema_fast - ema_slow
        
        # 计算信号线（MACD的EMA）
        signal_line = self.calculate_ema(macd_line, signal_period)
        
        # 计算柱状图
        histogram = macd_line - signal_line
        
        # 确定趋势
        if histogram.iloc[-1] > 0 and macd_line.iloc[-1] > signal_line.iloc[-1]:
            trend = "bullish"
        elif histogram.iloc[-1] < 0 and macd_line.iloc[-1] < signal_line.iloc[-1]:
            trend = "bearish"
        else:
            trend = "neutral"
        
        return {
            "macd_line": macd_line.iloc[-1],
            "signal_line": signal_line.iloc[-1],
            "histogram": histogram.iloc[-1],
            "trend": trend,
            "values": {
                "macd": macd_line.tolist(),
                "signal": signal_line.tolist(),
                "histogram": histogram.tolist()
            }
        }
    
    def calculate_ema(self, prices: pd.Series, period: int) -> pd.Series:
        """计算指数移动平均线（EMA）"""
        return prices.ewm(span=period, adjust=False).mean()
    
    def calculate_sma(self, prices: pd.Series, period: int) -> pd.Series:
        """计算简单移动平均线（SMA）"""
        return prices.rolling(window=period, min_periods=1).mean()
    
    def calculate_bollinger_bands(
        self,
        prices: pd.Series,
        period: int = 20,
        num_std: float = 2.0
    ) -> Dict[str, any]:
        """计算布林带"""
        sma = self.calculate_sma(prices, period)
        std = prices.rolling(window=period, min_periods=1).std()
        
        upper = sma + (std * num_std)
        middle = sma
        lower = sma - (std * num_std)
        
        # 计算带宽
        bandwidth = ((upper - lower) / middle) * 100
        
        # 确定价格在布林带中的位置
        current_price = prices.iloc[-1]
        current_upper = upper.iloc[-1]
        current_middle = middle.iloc[-1]
        current_lower = lower.iloc[-1]
        
        if current_price >= current_upper:
            position = "upper"
        elif current_price <= current_lower:
            position = "lower"
        else:
            position = "middle"
        
        return {
            "upper": current_upper,
            "middle": current_middle,
            "lower": current_lower,
            "bandwidth": bandwidth.iloc[-1],
            "position": position,
            "values": {
                "upper": upper.tolist(),
                "middle": middle.tolist(),
                "lower": lower.tolist()
            }
        }
    
    def calculate_atr(
        self,
        high: pd.Series,
        low: pd.Series,
        close: pd.Series,
        period: int = 14
    ) -> pd.Series:
        """计算平均真实波幅（ATR）"""
        # 计算真实波幅（TR）
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        
        # 计算ATR（TR的移动平均）
        atr = tr.rolling(window=period, min_periods=1).mean()
        
        return atr.fillna(0)
    
    def calculate_obv(self, close: pd.Series, volume: pd.Series) -> pd.Series:
        """计算能量潮指标（OBV）"""
        obv = pd.Series(index=close.index, dtype=float)
        obv.iloc[0] = volume.iloc[0]
        
        for i in range(1, len(close)):
            if close.iloc[i] > close.iloc[i - 1]:
                obv.iloc[i] = obv.iloc[i - 1] + volume.iloc[i]
            elif close.iloc[i] < close.iloc[i - 1]:
                obv.iloc[i] = obv.iloc[i - 1] - volume.iloc[i]
            else:
                obv.iloc[i] = obv.iloc[i - 1]
        
        return obv
    
    def calculate_support_resistance(
        self,
        prices: pd.Series,
        window: int = 20
    ) -> SupportResistance:
        """计算支撑位和阻力位"""
        # 使用局部最大值和最小值
        resistance_levels = []
        support_levels = []
        
        # 找出局部最大值（阻力位）
        for i in range(window, len(prices) - window):
            local_max = prices.iloc[i - window:i + window].max()
            if prices.iloc[i] == local_max:
                resistance_levels.append(float(local_max))
        
        # 找出局部最小值（支撑位）
        for i in range(window, len(prices) - window):
            local_min = prices.iloc[i - window:i + window].min()
            if prices.iloc[i] == local_min:
                support_levels.append(float(local_min))
        
        # 去重并排序
        resistance_levels = sorted(set(resistance_levels), reverse=True)[:5]
        support_levels = sorted(set(support_levels))[:5]
        
        # 找到当前最接近的支撑和阻力位
        current_price = prices.iloc[-1]
        
        current_support = None
        for level in reversed(support_levels):
            if level < current_price:
                current_support = level
                break
        
        current_resistance = None
        for level in resistance_levels:
            if level > current_price:
                current_resistance = level
                break
        
        return SupportResistance(
            support_levels=support_levels,
            resistance_levels=resistance_levels,
            current_support=current_support,
            current_resistance=current_resistance
        )
    
    def calculate_all_indicators(
        self,
        prices: pd.Series,
        volumes: Optional[pd.Series] = None,
        high: Optional[pd.Series] = None,
        low: Optional[pd.Series] = None
    ) -> Dict[str, any]:
        """计算所有技术指标"""
        if len(prices) < 50:
            logger.warning("价格数据不足，无法计算完整指标")
            return {}
        
        indicators = {}
        
        # RSI
        indicators["rsi"] = self.calculate_rsi(prices, 14).iloc[-1]
        indicators["rsi_7"] = self.calculate_rsi(prices, 7).iloc[-1]
        
        # MACD
        indicators["macd"] = self.calculate_macd(prices)
        
        # 移动平均线
        indicators["sma_20"] = self.calculate_sma(prices, 20).iloc[-1]
        indicators["sma_50"] = self.calculate_sma(prices, 50).iloc[-1]
        indicators["sma_200"] = self.calculate_sma(prices, 200).iloc[-1] if len(prices) >= 200 else None
        indicators["ema_12"] = self.calculate_ema(prices, 12).iloc[-1]
        indicators["ema_26"] = self.calculate_ema(prices, 26).iloc[-1]
        
        # 布林带
        if len(prices) >= 20:
            indicators["bollinger"] = self.calculate_bollinger_bands(prices)
        
        # ATR（如果有高低价数据）
        if high is not None and low is not None:
            indicators["atr"] = self.calculate_atr(high, low, prices).iloc[-1]
        
        # OBV（如果有成交量数据）
        if volumes is not None:
            indicators["obv"] = self.calculate_obv(prices, volumes).iloc[-1]
            indicators["obv_trend"] = "up" if indicators["obv"] > self.calculate_obv(prices, volumes).iloc[-20] else "down"
        
        # 支撑阻力位
        indicators["support_resistance"] = self.calculate_support_resistance(prices)
        
        # 趋势判断
        current_price = prices.iloc[-1]
        sma_20 = indicators["sma_20"]
        sma_50 = indicators["sma_50"]
        
        if current_price > sma_20 > sma_50:
            indicators["trend"] = "strong_uptrend"
        elif current_price > sma_20:
            indicators["trend"] = "uptrend"
        elif current_price < sma_20 < sma_50:
            indicators["trend"] = "strong_downtrend"
        elif current_price < sma_20:
            indicators["trend"] = "downtrend"
        else:
            indicators["trend"] = "sideways"
        
        # 看涨/看跌信号
        bullish_signals = 0
        bearish_signals = 0
        
        # RSI信号
        if 30 < indicators["rsi"] < 70:
            bullish_signals += 1
        elif indicators["rsi"] > 70:
            bearish_signals += 1
        
        # MACD信号
        if indicators["macd"]["trend"] == "bullish":
            bullish_signals += 1
        elif indicators["macd"]["trend"] == "bearish":
            bearish_signals += 1
        
        # 趋势信号
        if indicators["trend"] in ["strong_uptrend", "uptrend"]:
            bullish_signals += 1
        elif indicators["trend"] in ["strong_downtrend", "downtrend"]:
            bearish_signals += 1
        
        # 价格位置信号
        if "bollinger" in indicators:
            if indicators["bollinger"]["position"] == "lower":
                bullish_signals += 1
            elif indicators["bollinger"]["position"] == "upper":
                bearish_signals += 1
        
        indicators["bullish_signals"] = bullish_signals
        indicators["bearish_signals"] = bearish_signals
        indicators["signal_strength"] = abs(bullish_signals - bearish_signals)
        
        if bullish_signals > bearish_signals:
            indicators["overall_signal"] = "bullish"
        elif bearish_signals > bullish_signals:
            indicators["overall_signal"] = "bearish"
        else:
            indicators["overall_signal"] = "neutral"
        
        return indicators





