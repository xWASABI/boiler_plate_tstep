"""
Strategy Base Class and RSI Mean Reversion Strategy
"""

import pandas as pd
from datetime import datetime, time
from typing import Dict, List, Optional, Any
from abc import ABC, abstractmethod

from .indicators import RSI, SMA, ATR
from .portfolio import Portfolio, OrderSide, OrderType
from .data_handler import DataHandler


class Strategy(ABC):
    """
    Abstract base class for trading strategies
    """
    
    def __init__(self, name: str):
        self.name = name
        self.portfolio: Optional[Portfolio] = None
        self.data_handler: Optional[DataHandler] = None
        self.parameters: Dict[str, Any] = {}
        
    def set_portfolio(self, portfolio: Portfolio):
        """Set portfolio instance"""
        self.portfolio = portfolio
        
    def set_data_handler(self, data_handler: DataHandler):
        """Set data handler instance"""
        self.data_handler = data_handler
    
    @abstractmethod
    def on_bar(self, symbol: str, bar: pd.Series) -> None:
        """
        Called on each new bar
        
        Args:
            symbol: Trading symbol
            bar: Current market bar
        """
        pass
    
    @abstractmethod
    def initialize(self) -> None:
        """Initialize strategy"""
        pass
    
    def get_parameter(self, key: str, default: Any = None) -> Any:
        """Get strategy parameter"""
        return self.parameters.get(key, default)
    
    def set_parameter(self, key: str, value: Any) -> None:
        """Set strategy parameter"""
        self.parameters[key] = value


class RSIMeanReversionStrategy(Strategy):
    """
    RSI Mean Reversion Strategy based on the provided example
    
    Strategy Logic:
    - Enter long when RSI < oversold threshold and price > SMA
    - Enter short when RSI > overbought threshold and price < SMA
    - Use ATR for position sizing and stop/target levels
    - Exit on opposite RSI signals or stop/target hits
    """
    
    def __init__(self):
        super().__init__("RSI Mean Reversion")
        
        # Default parameters
        self.parameters = {
            'rsi_period': 14,
            'sma_period': 20,
            'atr_period': 14,
            'rsi_oversold': 30,
            'rsi_overbought': 70,
            'risk_per_trade': 0.01,
            'atr_volatility_filter': 0.005,
            'stop_atr_multiplier': 1.0,
            'target_atr_multiplier': 2.0,
            'max_trades_per_day': 3,
            'core_trading_start': time(9, 30),
            'core_trading_end': time(16, 0),
            'close_time': time(15, 55)
        }
        
        # Strategy state
        self.daily_trade_count = 0
        self.current_day = None
        self.pending_stop_orders = {}
        self.pending_target_orders = {}
        
    def initialize(self):
        """Initialize strategy"""
        print(f"Initializing {self.name} strategy...")
        print(f"Parameters: {self.parameters}")
        
    def on_bar(self, symbol: str, bar: pd.Series) -> None:
        """Process new market data bar"""
        if not self.portfolio:
            return
            
        current_time = bar.get('timestamp', datetime.now())
        
        # Check trading hours
        if not self._in_trading_hours(current_time.time()):
            return
            
        # Check daily trade limit
        self._check_and_reset_daily_count(current_time)
        if self.daily_trade_count >= self.get_parameter('max_trades_per_day'):
            return
            
        # Get historical data for indicators
        bars = self.data_handler.get_latest_bars(symbol, max(30, self.get_parameter('rsi_period') + 10))
        
        if bars is None or len(bars) < self.get_parameter('rsi_period'):
            print(f"⏳ {symbol} - Waiting for more data (have {len(bars) if bars is not None else 0} bars, need {self.get_parameter('rsi_period')})")
            return
            
        print(f"📈 {symbol} - Processing bar at {current_time.strftime('%H:%M:%S')} with {len(bars)} bars")
        
        # Calculate indicators
        rsi = self.calculate_rsi(bars['close'], self.get_parameter('rsi_period'))
        sma = self.calculate_sma(bars['close'], self.get_parameter('sma_period'))
        atr = self.calculate_atr(bars, self.get_parameter('atr_period'))
        
        # Get current values
        current_rsi = rsi.iloc[-1]
        current_sma = sma.iloc[-1]
        current_atr = atr.iloc[-1]
        current_price = bar['close']
        
        # Volatility filter
        volatility_threshold = current_price * self.get_parameter('atr_volatility_filter')
        if current_atr < volatility_threshold:
            print(f"⚡ {symbol} - Low volatility: ATR {current_atr:.2f} < {volatility_threshold:.2f}, skipping")
            return
            
        # Get current position
        position = self.portfolio.get_position(symbol)
        current_quantity = position.quantity if position else 0
        
        # Process pending orders
        self.portfolio.process_orders(symbol, bar)
        
        # Check for exits on existing positions
        if current_quantity != 0:
            print(f"👀 {symbol} - Checking exits for position: {current_quantity}")
            self._check_exits(symbol, bar, current_rsi, current_quantity)
            
        # Check for new entries (only if no position)
        if current_quantity == 0:
            self._check_entries(symbol, bar, current_rsi, current_sma, current_atr, current_price)
            
        # Update portfolio
        self.portfolio.update_portfolio(symbol, current_price, current_time)
    
    def _check_entries(self, symbol: str, bar: pd.Series, rsi: float, sma: float, 
                      atr: float, price: float) -> None:
        """Check for entry signals"""
        
        # Debug output for RSI signals
        rsi_oversold = self.get_parameter('rsi_oversold')
        rsi_overbought = self.get_parameter('rsi_overbought')
        
        print(f"📊 {symbol} - RSI: {rsi:.2f}, Price: ${price:.2f}, SMA: ${sma:.2f}")
        print(f"🎯 Thresholds - Oversold: {rsi_oversold}, Overbought: {rsi_overbought}")
        
        # Long entry: RSI oversold and price above SMA
        if (rsi < rsi_oversold and price > sma):
            print(f"🚀 LONG SIGNAL: RSI {rsi:.2f} < {rsi_oversold} and Price ${price:.2f} > SMA ${sma:.2f}")
            self._enter_long(symbol, bar, atr, price)
            
        # Short entry: RSI overbought and price below SMA  
        elif (rsi > rsi_overbought and price < sma):
            print(f"🔻 SHORT SIGNAL: RSI {rsi:.2f} > {rsi_overbought} and Price ${price:.2f} < SMA ${sma:.2f}")
            self._enter_short(symbol, bar, atr, price)
        else:
            print(f"⏸️  No signal - RSI in neutral zone or price/SMA condition not met")
    
    def _enter_long(self, symbol: str, bar: pd.Series, atr: float, price: float) -> None:
        """Enter long position"""
        
        # Calculate position size
        size = self._calculate_position_size(symbol, atr, price)
        if size <= 0:
            print(f"❌ {symbol} - Invalid position size: {size}")
            return
            
        print(f"📈 {symbol} - Entering LONG position: {size} contracts at ${price:.2f}")
        
        # Place market order
        order_id = self.portfolio.place_order(
            symbol=symbol,
            side=OrderSide.BUY,
            quantity=size,
            order_type=OrderType.MARKET,
            timestamp=bar.get('timestamp', datetime.now())
        )
        
        if order_id:
            print(f"✅ {symbol} - LONG order placed: {order_id}")
            
            # Calculate stop and target levels
            stop_price = price - (atr * self.get_parameter('stop_atr_multiplier'))
            target_price = price + (atr * self.get_parameter('target_atr_multiplier'))
            
            print(f"🛑 {symbol} - Stop: ${stop_price:.2f}, Target: ${target_price:.2f}")
            
            # Place protective stop
            stop_order_id = self.portfolio.place_order(
                symbol=symbol,
                side=OrderSide.SELL,
                quantity=size,
                order_type=OrderType.STOP,
                stop_price=stop_price,
                timestamp=bar.get('timestamp', datetime.now())
            )
            
            # Place profit target
            target_order_id = self.portfolio.place_order(
                symbol=symbol,
                side=OrderSide.SELL,
                quantity=size,
                order_type=OrderType.LIMIT,
                price=target_price,
                timestamp=bar.get('timestamp', datetime.now())
            )
            
            self.daily_trade_count += 1
            print(f"📊 {symbol} - Daily trade count: {self.daily_trade_count}")
        else:
            print(f"❌ {symbol} - Failed to place LONG order")
    
    def _enter_short(self, symbol: str, bar: pd.Series, atr: float, price: float) -> None:
        """Enter short position"""
        
        # Calculate position size
        size = self._calculate_position_size(symbol, atr, price)
        if size <= 0:
            return
            
        # Place market order
        order_id = self.portfolio.place_order(
            symbol=symbol,
            side=OrderSide.SELL,
            quantity=size,
            order_type=OrderType.MARKET,
            timestamp=bar.name
        )
        
        # Calculate stop and target levels
        stop_price = price + (atr * self.get_parameter('stop_atr_multiplier'))
        target_price = price - (atr * self.get_parameter('target_atr_multiplier'))
        
        # Place stop loss order
        stop_order_id = self.portfolio.place_order(
            symbol=symbol,
            side=OrderSide.BUY,
            quantity=size,
            order_type=OrderType.STOP,
            stop_price=stop_price,
            timestamp=bar.name
        )
        
        # Place target order  
        target_order_id = self.portfolio.place_order(
            symbol=symbol,
            side=OrderSide.BUY,
            quantity=size,
            order_type=OrderType.LIMIT,
            price=target_price,
            timestamp=bar.name
        )
        
        # Track orders
        self.pending_stop_orders[order_id] = stop_order_id
        self.pending_target_orders[order_id] = target_order_id
        
        self.daily_trade_count += 1
        print(f"Short entry: {symbol} @ {price:.2f}, Stop: {stop_price:.2f}, Target: {target_price:.2f}")
    
    def _check_exits(self, symbol: str, bar: pd.Series, rsi: float, quantity: int) -> None:
        """Check for exit signals"""
        
        # RSI-based exits
        if quantity > 0 and rsi > self.get_parameter('rsi_overbought'):
            # Close long position on overbought
            self._close_position(symbol, bar, "RSI Overbought")
            
        elif quantity < 0 and rsi < self.get_parameter('rsi_oversold'):
            # Close short position on oversold
            self._close_position(symbol, bar, "RSI Oversold")
    
    def _close_position(self, symbol: str, bar: pd.Series, reason: str) -> None:
        """Close position with market order"""
        
        position = self.portfolio.get_position(symbol)
        if not position or position.quantity == 0:
            return
            
        # Determine order side (opposite of position)
        side = OrderSide.SELL if position.quantity > 0 else OrderSide.BUY
        quantity = abs(position.quantity)
        
        # Place market order to close
        self.portfolio.place_order(
            symbol=symbol,
            side=side,
            quantity=quantity,
            order_type=OrderType.MARKET,
            timestamp=bar.name
        )
        
        # Cancel pending stop/target orders
        self._cancel_pending_orders(symbol)
        
        print(f"Position closed: {symbol} - {reason}")
    
    def _close_all_positions(self, symbol: str, bar: pd.Series) -> None:
        """Close all positions at market close"""
        
        position = self.portfolio.get_position(symbol)
        if position and position.quantity != 0:
            self._close_position(symbol, bar, "Market Close")
    
    def _cancel_pending_orders(self, symbol: str) -> None:
        """Cancel pending stop and target orders for symbol"""
        
        # Get all pending orders for symbol
        pending_orders = self.portfolio.get_open_orders(symbol)
        
        for order in pending_orders:
            if order.order_type in [OrderType.STOP, OrderType.LIMIT]:
                self.portfolio.cancel_order(order.order_id)
    
    def _calculate_position_size(self, symbol: str, atr: float, price: float) -> int:
        """Calculate position size based on risk management"""
        
        # Get account value and risk per trade
        account_value = self.portfolio.get_total_value()
        risk_per_trade = self.get_parameter('risk_per_trade')
        
        # Calculate dollar risk
        risk_dollars = account_value * risk_per_trade
        
        # Calculate stop distance
        stop_distance = atr * self.get_parameter('stop_atr_multiplier')
        
        # Get point value for symbol
        point_value = self.portfolio.get_point_value(symbol)
        
        # Calculate position size
        if stop_distance > 0 and point_value > 0:
            size = risk_dollars / (stop_distance * point_value)
            return max(1, int(size))
        
        return 1
    
    def _in_trading_hours(self, current_time: time) -> bool:
        """Check if current time is within trading hours"""
        start_time = self.get_parameter('core_trading_start')
        end_time = self.get_parameter('core_trading_end')
        
        return start_time <= current_time <= end_time
    
    def _check_and_reset_daily_count(self, current_time: datetime) -> None:
        """Reset daily trade count if new day"""
        current_date = current_time.date()
        
        if self.current_day is None or current_date != self.current_day:
            self.current_day = current_date
            self.daily_trade_count = 0
            print(f"New trading day: {current_date}")


class BuyAndHoldStrategy(Strategy):
    """
    Simple buy and hold strategy for comparison
    """
    
    def __init__(self):
        super().__init__("Buy and Hold")
        self.entered = False
        
    def initialize(self):
        """Initialize strategy"""
        print("Initializing Buy and Hold strategy...")
        
    def on_bar(self, symbol: str, bar: pd.Series) -> None:
        """Process new bar"""
        if not self.portfolio or self.entered:
            return
            
        # Enter on first bar
        size = 1  # Single contract
        
        self.portfolio.place_order(
            symbol=symbol,
            side=OrderSide.BUY,
            quantity=size,
            order_type=OrderType.MARKET,
            timestamp=bar.name
        )
        
        self.portfolio.process_orders(symbol, bar)
        self.portfolio.update_portfolio(symbol, bar['close'], bar.name)
        
        self.entered = True
        print(f"Buy and Hold entry: {symbol} @ {bar['close']:.2f}")


class MovingAverageCrossStrategy(Strategy):
    """
    Moving Average Crossover Strategy
    """
    
    def __init__(self):
        super().__init__("Moving Average Cross")
        
        self.parameters = {
            'fast_period': 10,
            'slow_period': 20,
            'position_size': 1
        }
        
    def initialize(self):
        """Initialize strategy"""
        print(f"Initializing {self.name} strategy...")
        print(f"Fast MA: {self.get_parameter('fast_period')}, Slow MA: {self.get_parameter('slow_period')}")
        
    def on_bar(self, symbol: str, bar: pd.Series) -> None:
        """Process new bar"""
        if not self.portfolio or not self.data_handler:
            return
            
        # Get historical data
        lookback = max(self.get_parameter('fast_period'), self.get_parameter('slow_period')) + 5
        hist_bars = self.data_handler.get_latest_bars(symbol, lookback)
        
        if len(hist_bars) < lookback:
            return
            
        # Calculate moving averages
        close_prices = hist_bars['close']
        fast_ma = SMA(close_prices, self.get_parameter('fast_period'))
        slow_ma = SMA(close_prices, self.get_parameter('slow_period'))
        
        if fast_ma.iloc[-1] is None or slow_ma.iloc[-1] is None:
            return
            
        current_fast = fast_ma.iloc[-1]
        current_slow = slow_ma.iloc[-1]
        prev_fast = fast_ma.iloc[-2] if len(fast_ma) > 1 else None
        prev_slow = slow_ma.iloc[-2] if len(slow_ma) > 1 else None
        
        if prev_fast is None or prev_slow is None:
            return
            
        # Get current position
        position = self.portfolio.get_position(symbol)
        current_quantity = position.quantity if position else 0
        
        # Process orders
        self.portfolio.process_orders(symbol, bar)
        
        # Check for signals
        # Bullish crossover: fast MA crosses above slow MA
        if prev_fast <= prev_slow and current_fast > current_slow and current_quantity <= 0:
            if current_quantity < 0:
                # Close short position
                self.portfolio.place_order(
                    symbol=symbol,
                    side=OrderSide.BUY,
                    quantity=abs(current_quantity),
                    order_type=OrderType.MARKET,
                    timestamp=bar.name
                )
            
            # Open long position
            self.portfolio.place_order(
                symbol=symbol,
                side=OrderSide.BUY,
                quantity=self.get_parameter('position_size'),
                order_type=OrderType.MARKET,
                timestamp=bar.name
            )
            
            print(f"MA Cross Long: {symbol} @ {bar['close']:.2f}")
            
        # Bearish crossover: fast MA crosses below slow MA
        elif prev_fast >= prev_slow and current_fast < current_slow and current_quantity >= 0:
            if current_quantity > 0:
                # Close long position
                self.portfolio.place_order(
                    symbol=symbol,
                    side=OrderSide.SELL,
                    quantity=current_quantity,
                    order_type=OrderType.MARKET,
                    timestamp=bar.name
                )
            
            # Open short position  
            self.portfolio.place_order(
                symbol=symbol,
                side=OrderSide.SELL,
                quantity=self.get_parameter('position_size'),
                order_type=OrderType.MARKET,
                timestamp=bar.name
            )
            
            print(f"MA Cross Short: {symbol} @ {bar['close']:.2f}")
        
        # Update portfolio
        self.portfolio.update_portfolio(symbol, bar['close'], bar.name)
