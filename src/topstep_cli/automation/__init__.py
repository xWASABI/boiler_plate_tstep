"""
Trading Automation Module

This module provides automated trading capabilities using backtesting strategies
for live trading with real-time market data and order execution.
"""

from .live_trading_engine import LiveTradingEngine
from .market_data_feed import MarketDataFeed
from .order_manager import OrderManager
from .risk_manager import RiskManager
from .trade_automation import TradeAutomation

__all__ = [
    'LiveTradingEngine',
    'MarketDataFeed', 
    'OrderManager',
    'RiskManager',
    'TradeAutomation'
]
