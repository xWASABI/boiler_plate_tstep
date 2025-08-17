"""
Technical Indicators for Backtesting
"""

import pandas as pd
import numpy as np
from typing import Union


def RSI(series: pd.Series, period: int = 14) -> pd.Series:
    """
    Calculate Relative Strength Index (RSI)
    
    Args:
        series: Price series (typically close prices)
        period: RSI calculation period (default: 14)
        
    Returns:
        RSI values as pandas Series
    """
    delta = series.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    
    return rsi


def SMA(series: pd.Series, period: int = 20) -> pd.Series:
    """
    Calculate Simple Moving Average (SMA)
    
    Args:
        series: Price series
        period: Moving average period (default: 20)
        
    Returns:
        SMA values as pandas Series
    """
    return series.rolling(window=period).mean()


def EMA(series: pd.Series, period: int = 20) -> pd.Series:
    """
    Calculate Exponential Moving Average (EMA)
    
    Args:
        series: Price series
        period: EMA period (default: 20)
        
    Returns:
        EMA values as pandas Series
    """
    return series.ewm(span=period).mean()


def ATR(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
    """
    Calculate Average True Range (ATR)
    
    Args:
        high: High prices series
        low: Low prices series
        close: Close prices series
        period: ATR calculation period (default: 14)
        
    Returns:
        ATR values as pandas Series
    """
    prev_close = close.shift(1)
    
    tr1 = high - low
    tr2 = abs(high - prev_close)
    tr3 = abs(low - prev_close)
    
    true_range = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    atr = true_range.rolling(window=period).mean()
    
    return atr


def MACD(series: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> tuple:
    """
    Calculate MACD (Moving Average Convergence Divergence)
    
    Args:
        series: Price series
        fast: Fast EMA period (default: 12)
        slow: Slow EMA period (default: 26)
        signal: Signal line EMA period (default: 9)
        
    Returns:
        Tuple of (macd_line, signal_line, histogram)
    """
    ema_fast = EMA(series, fast)
    ema_slow = EMA(series, slow)
    
    macd_line = ema_fast - ema_slow
    signal_line = EMA(macd_line, signal)
    histogram = macd_line - signal_line
    
    return macd_line, signal_line, histogram


def BollingerBands(series: pd.Series, period: int = 20, std_dev: float = 2.0) -> tuple:
    """
    Calculate Bollinger Bands
    
    Args:
        series: Price series
        period: Moving average period (default: 20)
        std_dev: Standard deviation multiplier (default: 2.0)
        
    Returns:
        Tuple of (upper_band, middle_band, lower_band)
    """
    middle_band = SMA(series, period)
    std = series.rolling(window=period).std()
    
    upper_band = middle_band + (std * std_dev)
    lower_band = middle_band - (std * std_dev)
    
    return upper_band, middle_band, lower_band


def StochasticOscillator(high: pd.Series, low: pd.Series, close: pd.Series, 
                        k_period: int = 14, d_period: int = 3) -> tuple:
    """
    Calculate Stochastic Oscillator
    
    Args:
        high: High prices series
        low: Low prices series
        close: Close prices series
        k_period: %K period (default: 14)
        d_period: %D period (default: 3)
        
    Returns:
        Tuple of (%K, %D)
    """
    lowest_low = low.rolling(window=k_period).min()
    highest_high = high.rolling(window=k_period).max()
    
    k_percent = 100 * ((close - lowest_low) / (highest_high - lowest_low))
    d_percent = k_percent.rolling(window=d_period).mean()
    
    return k_percent, d_percent


def WilliamsR(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
    """
    Calculate Williams %R
    
    Args:
        high: High prices series
        low: Low prices series
        close: Close prices series
        period: Calculation period (default: 14)
        
    Returns:
        Williams %R values as pandas Series
    """
    highest_high = high.rolling(window=period).max()
    lowest_low = low.rolling(window=period).min()
    
    williams_r = -100 * ((highest_high - close) / (highest_high - lowest_low))
    
    return williams_r


def CCI(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 20) -> pd.Series:
    """
    Calculate Commodity Channel Index (CCI)
    
    Args:
        high: High prices series
        low: Low prices series
        close: Close prices series
        period: CCI calculation period (default: 20)
        
    Returns:
        CCI values as pandas Series
    """
    typical_price = (high + low + close) / 3
    sma_tp = SMA(typical_price, period)
    mean_deviation = typical_price.rolling(window=period).apply(
        lambda x: np.mean(np.abs(x - x.mean()))
    )
    
    cci = (typical_price - sma_tp) / (0.015 * mean_deviation)
    
    return cci


def ROC(series: pd.Series, period: int = 12) -> pd.Series:
    """
    Calculate Rate of Change (ROC)
    
    Args:
        series: Price series
        period: ROC calculation period (default: 12)
        
    Returns:
        ROC values as pandas Series
    """
    return ((series / series.shift(period)) - 1) * 100
