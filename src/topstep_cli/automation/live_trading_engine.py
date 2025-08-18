"""
Live Trading Engine

Adapts the backtesting engine for live trading with real-time data feeds,
order execution, and risk management integration.
"""

import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Type
from threading import Thread, Event
import signal
import sys

from ..api_client import TopstepAPI
from ..backtesting.strategy import Strategy, RSIMeanReversionStrategy
from ..backtesting.data_handler import DataHandler
from .market_data_feed import MarketDataFeed, MarketBar
from .order_manager import OrderManager, LiveOrder, OrderStatus
from .risk_manager import RiskManager, RiskEvent, RiskLevel


class LiveDataHandler(DataHandler):
    """
    Live data handler that adapts market feed data for strategy consumption
    """
    
    def __init__(self, market_feed: MarketDataFeed, api_client: TopstepAPI):
        super().__init__(api_client)
        self.market_feed = market_feed
        self.current_index = 0
    
    def fetch_historical_data(self, symbol: str, start_date: str, 
                            end_date: str, timeframe: str = '1m') -> Optional[Any]:
        """Fetch historical data from market feed"""
        bars = self.market_feed.get_latest_bars(symbol, 1000)
        return bars if not bars.empty else None
    
    def get_latest_bars(self, symbol: str, count: int) -> Any:
        """Get latest bars from market feed"""
        return self.market_feed.get_latest_bars(symbol, count)
    
    def get_current_price(self, symbol: str) -> Optional[float]:
        """Get current price from market feed"""
        return self.market_feed.get_current_price(symbol)


class LivePortfolioAdapter:
    """
    Adapter to make OrderManager compatible with strategy portfolio interface
    """
    
    def __init__(self, order_manager: OrderManager, initial_cash: float = 100000.0):
        self.order_manager = order_manager
        self.cash = initial_cash
        self.initial_cash = initial_cash
    
    def place_order(self, symbol: str, side: Any, quantity: int, 
                   order_type: Any, price: Optional[float] = None,
                   stop_price: Optional[float] = None, timestamp: Optional[Any] = None) -> str:
        """Place order via order manager"""
        order = self.order_manager.create_order(
            symbol=symbol,
            side=side,
            quantity=quantity,
            order_type=order_type,
            price=price,
            stop_price=stop_price,
            strategy_name="LiveTrading"
        )
        
        if self.order_manager.submit_order(order):
            return order.order_id
        return ""
    
    def get_position(self, symbol: str) -> Optional[Any]:
        """Get position from order manager"""
        return self.order_manager.get_position(symbol)
    
    def get_total_value(self) -> float:
        """Calculate total portfolio value"""
        total_value = self.cash
        
        positions = self.order_manager.get_all_positions()
        for position in positions.values():
            total_value += position.market_value
        
        return total_value
    
    def process_orders(self, symbol: str, bar: Any) -> None:
        """Process orders (handled automatically by order manager)"""
        pass
    
    def update_portfolio(self, symbol: str, current_price: float, timestamp: Any) -> None:
        """Update portfolio values"""
        # Update positions with current prices
        self.order_manager.update_positions({symbol: current_price})
    
    def get_point_value(self, symbol: str) -> float:
        """Get point value for symbol (simplified)"""
        # This should be loaded from configuration or API
        point_values = {
            'CON.F.US.MNQ.U25': 5.0,  # Micro NASDAQ
            'CON.F.US.ES.U25': 12.5,  # E-mini S&P 500
            'CON.F.US.RTY.U25': 10.0,  # E-mini Russell 2000
        }
        return point_values.get(symbol, 1.0)
    
    def get_open_orders(self, symbol: str) -> List[Any]:
        """Get open orders for symbol"""
        return self.order_manager.get_active_orders(symbol)
    
    def cancel_order(self, order_id: str) -> bool:
        """Cancel order"""
        return self.order_manager.cancel_order(order_id)


class LiveTradingEngine:
    """
    Live trading engine that executes strategies in real-time
    
    Integrates market data feed, order management, risk controls,
    and strategy execution for automated trading.
    """
    
    def __init__(self, api_client: TopstepAPI, initial_capital: float = 100000.0, account_id: Optional[int] = None):
        self.api = api_client
        self.initial_capital = initial_capital
        self.account_id = account_id
        
        # Core components
        self.market_feed = MarketDataFeed(api_client)
        # Convert account_id to string if provided (API expects string)
        account_id_str = str(account_id) if account_id else None
        self.order_manager = OrderManager(api_client, account_id_str)
        self.data_handler = LiveDataHandler(self.market_feed, api_client)
        self.portfolio_adapter = LivePortfolioAdapter(self.order_manager, initial_capital)
        self.risk_manager = RiskManager(self.order_manager, self.market_feed)
        
        # Trading state
        self.strategy: Optional[Strategy] = None
        self.symbols: List[str] = []
        self.running = False
        self.paused = False
        
        # Threading
        self.trading_thread: Optional[Thread] = None
        self.stop_event = Event()
        
        # Configuration
        self.update_interval = 60.0  # Strategy update interval in seconds
        self.paper_trading = True  # Default to paper trading
        
        # Statistics
        self.start_time: Optional[datetime] = None
        self.total_bars_processed = 0
        self.last_strategy_update = datetime.now()
        
        # Setup callbacks
        self._setup_callbacks()
        
        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def set_strategy(self, strategy: Strategy) -> None:
        """Set trading strategy"""
        self.strategy = strategy
        strategy.set_portfolio(self.portfolio_adapter)
        strategy.set_data_handler(self.data_handler)
        print(f"🎯 Strategy set: {strategy.name}")
    
    def add_symbol(self, symbol: str, timeframe: str = '1m') -> bool:
        """
        Add symbol for trading
        
        Args:
            symbol: Trading symbol
            timeframe: Data timeframe
            
        Returns:
            True if successfully added
        """
        if symbol not in self.symbols:
            self.symbols.append(symbol)
            
            # Subscribe to market data
            success = self.market_feed.subscribe(
                symbol=symbol,
                timeframe=timeframe,
                callback=self._on_new_market_data
            )
            
            if success:
                print(f"✅ Added symbol: {symbol} ({timeframe})")
                return True
            else:
                self.symbols.remove(symbol)
                print(f"❌ Failed to add symbol: {symbol}")
                return False
        else:
            print(f"⚠️  Symbol {symbol} already added")
            return True
    
    def remove_symbol(self, symbol: str) -> bool:
        """Remove symbol from trading"""
        if symbol in self.symbols:
            self.symbols.remove(symbol)
            self.market_feed.unsubscribe(symbol)
            print(f"❌ Removed symbol: {symbol}")
            return True
        return False
    
    def set_paper_trading(self, enabled: bool) -> None:
        """Enable/disable paper trading"""
        self.paper_trading = enabled
        self.order_manager.set_paper_trading(enabled)
        mode = "PAPER" if enabled else "LIVE"
        print(f"📋 Trading mode: {mode}")
    
    def enable_risk_management(self, enabled: bool = True) -> None:
        """Enable/disable risk management"""
        self.risk_manager.enable_risk_management(enabled)
    
    def start_trading(self) -> bool:
        """Start live trading"""
        if self.running:
            print("⚠️  Trading engine already running")
            return False
        
        if not self.strategy:
            print("❌ No strategy set")
            return False
        
        if not self.symbols:
            print("❌ No symbols added")
            return False
        
        if not self.api.is_authenticated():
            print("❌ Not authenticated with API")
            return False
        
        print("🚀 Starting live trading engine...")
        
        # Initialize strategy
        self.strategy.initialize()
        
        # Start market data feed
        if not self.market_feed.start():
            print("❌ Failed to start market data feed")
            return False
        
        # Start trading loop
        self.running = True
        self.start_time = datetime.now()
        self.stop_event.clear()
        
        self.trading_thread = Thread(target=self._trading_loop, daemon=True)
        self.trading_thread.start()
        
        print("✅ Live trading started")
        print(f"   Strategy: {self.strategy.name}")
        print(f"   Symbols: {', '.join(self.symbols)}")
        print(f"   Mode: {'PAPER' if self.paper_trading else 'LIVE'}")
        print(f"   Capital: ${self.initial_capital:,.2f}")
        
        return True
    
    def stop_trading(self) -> None:
        """Stop live trading"""
        if not self.running:
            print("⚠️  Trading engine not running")
            return
        
        print("⏹️  Stopping live trading...")
        
        # Set stop flag
        self.running = False
        self.stop_event.set()
        
        # Wait for trading thread to finish
        if self.trading_thread:
            self.trading_thread.join(timeout=30)
        
        # Stop market data feed
        self.market_feed.stop()
        
        print("✅ Live trading stopped")
        
        # Print session summary
        self._print_session_summary()
    
    def pause_trading(self) -> None:
        """Pause trading (keep data feed active)"""
        self.paused = True
        print("⏸️  Trading paused")
    
    def resume_trading(self) -> None:
        """Resume trading"""
        self.paused = False
        print("▶️  Trading resumed")
    
    def emergency_stop(self, reason: str = "Manual emergency stop") -> None:
        """Trigger emergency stop"""
        self.risk_manager.trigger_emergency_stop(reason)
        self.stop_trading()
    
    def get_status(self) -> Dict[str, Any]:
        """Get current trading engine status"""
        return {
            'running': self.running,
            'paused': self.paused,
            'strategy': self.strategy.name if self.strategy else None,
            'symbols': self.symbols,
            'paper_trading': self.paper_trading,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'uptime_seconds': (datetime.now() - self.start_time).total_seconds() if self.start_time else 0,
            'total_bars_processed': self.total_bars_processed,
            'last_update': self.last_strategy_update.isoformat(),
            'portfolio_value': self.portfolio_adapter.get_total_value(),
            'market_feed_status': {symbol: self.market_feed.get_market_status(symbol) 
                                 for symbol in self.symbols},
            'order_stats': self.order_manager.get_order_statistics(),
            'risk_status': self.risk_manager.get_risk_status()
        }
    
    def _trading_loop(self) -> None:
        """Main trading loop"""
        print("🔄 Trading loop started")
        
        while self.running and not self.stop_event.is_set():
            try:
                # Perform risk checks
                self.risk_manager.perform_risk_check()
                
                # Check if trading is paused or stopped by risk manager
                if self.paused or self.risk_manager.emergency_stop:
                    time.sleep(5)
                    continue
                
                # Update strategy for each symbol
                for symbol in self.symbols:
                    self._update_strategy_for_symbol(symbol)
                
                self.last_strategy_update = datetime.now()
                
                # Sleep until next update
                time.sleep(self.update_interval)
                
            except Exception as e:
                print(f"❌ Error in trading loop: {e}")
                time.sleep(10)  # Wait before retrying
        
        print("🔄 Trading loop ended")
    
    def _update_strategy_for_symbol(self, symbol: str) -> None:
        """Update strategy for a specific symbol"""
        try:
            # Get latest bar
            bars = self.market_feed.get_latest_bars(symbol, 1)
            if bars.empty:
                return
            
            latest_bar = bars.iloc[-1]
            
            # Call strategy
            self.strategy.on_bar(symbol, latest_bar)
            
            self.total_bars_processed += 1
            
        except Exception as e:
            print(f"❌ Error updating strategy for {symbol}: {e}")
    
    def _on_new_market_data(self, symbol: str, bar: MarketBar) -> None:
        """Callback for new market data"""
        # This could trigger immediate strategy updates for tick-based strategies
        pass
    
    def _on_order_update(self, order: LiveOrder) -> None:
        """Callback for order updates"""
        print(f"📊 Order update: {order.symbol} {order.status.value} - {order.order_id}")
    
    def _on_risk_event(self, event: RiskEvent) -> None:
        """Callback for risk events"""
        if event.level in [RiskLevel.HIGH, RiskLevel.CRITICAL]:
            print(f"🚨 Risk event: {event.message}")
            
            # Auto-pause trading on critical events
            if event.level == RiskLevel.CRITICAL:
                self.pause_trading()
    
    def _setup_callbacks(self) -> None:
        """Setup callbacks for components"""
        self.order_manager.add_order_callback(self._on_order_update)
        self.risk_manager.add_risk_callback(self._on_risk_event)
    
    def _signal_handler(self, signum: int, frame) -> None:
        """Handle system signals for graceful shutdown"""
        print(f"\n📡 Received signal {signum}, shutting down gracefully...")
        self.stop_trading()
        sys.exit(0)
    
    def _print_session_summary(self) -> None:
        """Print trading session summary"""
        if not self.start_time:
            return
        
        session_duration = datetime.now() - self.start_time
        hours = session_duration.total_seconds() / 3600
        
        print("\n" + "="*50)
        print("📊 TRADING SESSION SUMMARY")
        print("="*50)
        print(f"Duration: {session_duration}")
        print(f"Bars processed: {self.total_bars_processed}")
        print(f"Bars per hour: {self.total_bars_processed / hours:.1f}" if hours > 0 else "N/A")
        
        # Order statistics
        order_stats = self.order_manager.get_order_statistics()
        print(f"Total orders: {order_stats['total_orders']}")
        print(f"Filled orders: {order_stats['filled_orders']}")
        print(f"Fill rate: {order_stats['fill_rate']:.1f}%")
        
        # Portfolio performance
        final_value = self.portfolio_adapter.get_total_value()
        total_return = final_value - self.initial_capital
        return_pct = (total_return / self.initial_capital) * 100 if self.initial_capital > 0 else 0
        
        print(f"Initial capital: ${self.initial_capital:,.2f}")
        print(f"Final value: ${final_value:,.2f}")
        print(f"Total return: ${total_return:,.2f} ({return_pct:+.2f}%)")
        
        # Risk events
        risk_events = self.risk_manager.get_risk_events(hours=24)
        print(f"Risk events: {len(risk_events)}")
        
        print("="*50)


def create_rsi_live_trader(api_client: TopstepAPI, symbol: str, 
                          rsi_params: Optional[Dict[str, Any]] = None) -> LiveTradingEngine:
    """
    Create a live trading engine with RSI strategy
    
    Args:
        api_client: Authenticated API client
        symbol: Trading symbol
        rsi_params: RSI strategy parameters
        
    Returns:
        Configured LiveTradingEngine
    """
    # Create trading engine
    engine = LiveTradingEngine(api_client, initial_capital=100000.0)
    
    # Create RSI strategy
    strategy = RSIMeanReversionStrategy()
    
    # Apply custom parameters if provided
    if rsi_params:
        for key, value in rsi_params.items():
            strategy.set_parameter(key, value)
    
    # Configure engine
    engine.set_strategy(strategy)
    engine.add_symbol(symbol, timeframe='1m')
    engine.set_paper_trading(True)  # Default to paper trading
    
    return engine


# Example usage
if __name__ == "__main__":
    # This would typically be run from the CLI
    print("Live Trading Engine - Use via CLI or import as module")
