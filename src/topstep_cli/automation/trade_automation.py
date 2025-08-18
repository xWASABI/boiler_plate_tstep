"""
Trade Automation Main Module

High-level interface for automated trading with backtesting strategies.
Provides easy setup and management of live trading automation.
"""

import json
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any, Type
from dataclasses import dataclass

from ..api_client import TopstepAPI
from ..backtesting.strategy import Strategy, RSIMeanReversionStrategy, MovingAverageCrossStrategy
from .live_trading_engine import LiveTradingEngine, create_rsi_live_trader
from .risk_manager import RiskLimits, RiskManager
from .order_manager import OrderManager
from .market_data_feed import MarketDataFeed, SimulatedMarketFeed


@dataclass
class AutomationConfig:
    """Configuration for trade automation"""
    # Strategy settings
    strategy_name: str = "RSI"
    strategy_params: Dict[str, Any] = None
    
    # Symbols and timeframes
    symbols: List[str] = None
    timeframe: str = "1m"
    
    # Trading settings
    paper_trading: bool = True
    initial_capital: float = 100000.0
    account_id: Optional[int] = None  # Trading account ID
    
    # Risk management
    enable_risk_management: bool = True
    risk_limits: Optional[RiskLimits] = None
    
    # Timing
    update_interval: float = 60.0  # seconds
    
    # Data settings
    use_simulated_data: bool = False
    simulation_speed: float = 1.0
    
    def __post_init__(self):
        if self.strategy_params is None:
            self.strategy_params = {}
        if self.symbols is None:
            self.symbols = ["CON.F.US.MNQ.U25"]
        if self.risk_limits is None:
            self.risk_limits = RiskLimits()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'strategy_name': self.strategy_name,
            'strategy_params': self.strategy_params,
            'symbols': self.symbols,
            'timeframe': self.timeframe,
            'paper_trading': self.paper_trading,
            'initial_capital': self.initial_capital,
            'account_id': self.account_id,
            'enable_risk_management': self.enable_risk_management,
            'risk_limits': self.risk_limits.to_dict() if self.risk_limits else None,
            'update_interval': self.update_interval,
            'use_simulated_data': self.use_simulated_data,
            'simulation_speed': self.simulation_speed
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AutomationConfig':
        """Create from dictionary"""
        config = cls()
        
        for key, value in data.items():
            if key == 'risk_limits' and value:
                # Convert risk limits dict back to RiskLimits object
                risk_limits = RiskLimits()
                for limit_key, limit_value in value.items():
                    if hasattr(risk_limits, limit_key):
                        if limit_key.endswith('_time'):
                            setattr(risk_limits, limit_key, datetime.strptime(limit_value, '%H:%M').time())
                        else:
                            setattr(risk_limits, limit_key, limit_value)
                config.risk_limits = risk_limits
            elif hasattr(config, key):
                setattr(config, key, value)
        
        return config


class TradeAutomation:
    """
    Main trade automation orchestrator
    
    Provides high-level interface for setting up and running
    automated trading with backtesting strategies.
    """
    
    def __init__(self, api_client: TopstepAPI, config: Optional[AutomationConfig] = None):
        self.api = api_client
        self.config = config or AutomationConfig()
        
        # Core components
        self.engine: Optional[LiveTradingEngine] = None
        self.strategy: Optional[Strategy] = None
        
        # Configuration paths
        self.config_dir = Path.home() / ".topstep-cli" / "automation"
        self.config_dir.mkdir(parents=True, exist_ok=True)
        
        # Available strategies
        self.available_strategies = {
            'RSI': RSIMeanReversionStrategy,
            'MovingAverage': MovingAverageCrossStrategy,
        }
        
        # Status tracking
        self.session_start_time: Optional[datetime] = None
        self.is_running = False
    
    def set_config(self, config: AutomationConfig) -> None:
        """Set automation configuration"""
        self.config = config
        print(f"⚙️  Configuration updated")
        print(f"   Strategy: {config.strategy_name}")
        print(f"   Symbols: {', '.join(config.symbols)}")
        print(f"   Mode: {'PAPER' if config.paper_trading else 'LIVE'}")
    
    def load_config_from_file(self, filepath: str) -> None:
        """Load configuration from JSON file"""
        try:
            with open(filepath, 'r') as f:
                data = json.load(f)
            
            self.config = AutomationConfig.from_dict(data)
            print(f"📋 Loaded configuration from {filepath}")
            
        except Exception as e:
            print(f"❌ Error loading configuration: {e}")
    
    def save_config_to_file(self, filepath: str) -> None:
        """Save configuration to JSON file"""
        try:
            with open(filepath, 'w') as f:
                json.dump(self.config.to_dict(), f, indent=2)
            
            print(f"💾 Saved configuration to {filepath}")
            
        except Exception as e:
            print(f"❌ Error saving configuration: {e}")
    
    def create_default_rsi_config(self) -> AutomationConfig:
        """Create default RSI configuration"""
        return AutomationConfig(
            strategy_name="RSI",
            strategy_params={
                'rsi_period': 14,
                'sma_period': 20,
                'atr_period': 14,
                'rsi_oversold': 30,
                'rsi_overbought': 70,
                'risk_per_trade': 0.01,
                'atr_volatility_filter': 0.005,
                'stop_atr_multiplier': 1.0,
                'target_atr_multiplier': 2.0,
                'max_trades_per_day': 3
            },
            symbols=["CON.F.US.MNQ.U25"],
            timeframe="1m",
            paper_trading=True,
            initial_capital=100000.0,
            enable_risk_management=True
        )
    
    def setup_engine(self) -> bool:
        """Setup trading engine with current configuration"""
        try:
            print("🔧 Setting up trading engine...")
            
            # Create trading engine
            self.engine = LiveTradingEngine(self.api, self.config.initial_capital, self.config.account_id)
            
            # Create and configure strategy
            strategy_class = self.available_strategies.get(self.config.strategy_name)
            if not strategy_class:
                print(f"❌ Unknown strategy: {self.config.strategy_name}")
                return False
            
            self.strategy = strategy_class()
            
            # Apply strategy parameters
            for key, value in self.config.strategy_params.items():
                self.strategy.set_parameter(key, value)
            
            # Set strategy
            self.engine.set_strategy(self.strategy)
            
            # Add symbols
            for symbol in self.config.symbols:
                if not self.engine.add_symbol(symbol, self.config.timeframe):
                    print(f"❌ Failed to add symbol: {symbol}")
                    return False
            
            # Configure trading mode
            self.engine.set_paper_trading(self.config.paper_trading)
            
            # Configure risk management
            self.engine.enable_risk_management(self.config.enable_risk_management)
            if self.config.risk_limits:
                self.engine.risk_manager.set_risk_limits(self.config.risk_limits)
            
            # Set update interval
            self.engine.update_interval = self.config.update_interval
            
            # Setup simulated data if requested
            if self.config.use_simulated_data:
                self._setup_simulated_data()
            
            print("✅ Trading engine setup complete")
            return True
            
        except Exception as e:
            print(f"❌ Error setting up engine: {e}")
            return False
    
    def start_automation(self) -> bool:
        """Start automated trading"""
        if self.is_running:
            print("⚠️  Automation already running")
            return False
        
        if not self.engine:
            if not self.setup_engine():
                return False
        
        print("🚀 Starting trade automation...")
        
        # Validate API authentication
        if not self.api.is_authenticated():
            print("❌ Not authenticated with API")
            return False
        
        # Start trading engine
        if self.engine.start_trading():
            self.is_running = True
            self.session_start_time = datetime.now()
            
            print("✅ Trade automation started successfully")
            print(f"   Strategy: {self.config.strategy_name}")
            print(f"   Symbols: {', '.join(self.config.symbols)}")
            print(f"   Mode: {'PAPER' if self.config.paper_trading else 'LIVE'}")
            print(f"   Risk Management: {'ENABLED' if self.config.enable_risk_management else 'DISABLED'}")
            
            return True
        else:
            print("❌ Failed to start trading engine")
            return False
    
    def stop_automation(self) -> None:
        """Stop automated trading"""
        if not self.is_running:
            print("⚠️  Automation not running")
            return
        
        print("⏹️  Stopping trade automation...")
        
        if self.engine:
            self.engine.stop_trading()
        
        self.is_running = False
        print("✅ Trade automation stopped")
    
    def pause_automation(self) -> None:
        """Pause automated trading"""
        if not self.is_running:
            print("⚠️  Automation not running")
            return
        
        if self.engine:
            self.engine.pause_trading()
    
    def resume_automation(self) -> None:
        """Resume automated trading"""
        if not self.is_running:
            print("⚠️  Automation not running")
            return
        
        if self.engine:
            self.engine.resume_trading()
    
    def emergency_stop(self, reason: str = "Manual emergency stop") -> None:
        """Trigger emergency stop"""
        if self.engine:
            self.engine.emergency_stop(reason)
        self.stop_automation()
    
    def get_status(self) -> Dict[str, Any]:
        """Get automation status"""
        base_status = {
            'is_running': self.is_running,
            'session_start_time': self.session_start_time.isoformat() if self.session_start_time else None,
            'config': self.config.to_dict(),
            'api_authenticated': self.api.is_authenticated()
        }
        
        if self.engine:
            engine_status = self.engine.get_status()
            base_status.update(engine_status)
        
        return base_status
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get performance summary"""
        if not self.engine:
            return {'error': 'Engine not initialized'}
        
        status = self.engine.get_status()
        order_stats = status.get('order_stats', {})
        risk_status = status.get('risk_status', {})
        
        # Calculate basic performance metrics
        portfolio_value = status.get('portfolio_value', self.config.initial_capital)
        total_return = portfolio_value - self.config.initial_capital
        return_pct = (total_return / self.config.initial_capital) * 100 if self.config.initial_capital > 0 else 0
        
        return {
            'initial_capital': self.config.initial_capital,
            'current_value': portfolio_value,
            'total_return': total_return,
            'return_percentage': return_pct,
            'total_trades': order_stats.get('total_trades', 0),
            'filled_orders': order_stats.get('filled_orders', 0),
            'fill_rate': order_stats.get('fill_rate', 0),
            'daily_pnl': risk_status.get('daily_pnl', 0),
            'current_drawdown': risk_status.get('current_drawdown', 0),
            'risk_events': risk_status.get('risk_events_today', 0),
            'uptime_hours': status.get('uptime_seconds', 0) / 3600,
            'bars_processed': status.get('total_bars_processed', 0)
        }
    
    def monitor_status(self, duration_minutes: int = 60, check_interval: int = 30) -> None:
        """
        Monitor automation status for specified duration
        
        Args:
            duration_minutes: How long to monitor (minutes)
            check_interval: How often to check status (seconds)
        """
        if not self.is_running:
            print("❌ Automation not running")
            return
        
        print(f"👀 Monitoring automation for {duration_minutes} minutes...")
        print(f"   Check interval: {check_interval} seconds")
        print("   Press Ctrl+C to stop monitoring")
        
        end_time = datetime.now() + timedelta(minutes=duration_minutes)
        
        try:
            while datetime.now() < end_time and self.is_running:
                # Get and display status
                status = self.get_status()
                performance = self.get_performance_summary()
                
                print(f"\n📊 Status Update - {datetime.now().strftime('%H:%M:%S')}")
                print(f"   Portfolio Value: ${performance['current_value']:,.2f}")
                print(f"   Total Return: ${performance['total_return']:+,.2f} ({performance['return_percentage']:+.2f}%)")
                print(f"   Daily P&L: ${performance['daily_pnl']:+,.2f}")
                print(f"   Total Trades: {performance['total_trades']}")
                print(f"   Active Orders: {status.get('order_stats', {}).get('active_orders', 0)}")
                print(f"   Risk Events: {performance['risk_events']}")
                
                # Sleep until next check
                time.sleep(check_interval)
                
        except KeyboardInterrupt:
            print("\n⏹️  Monitoring stopped by user")
        
        print("✅ Monitoring complete")
    
    def _setup_simulated_data(self) -> None:
        """Setup simulated market data for testing"""
        if not self.engine:
            return
        
        try:
            from ..backtesting.data_handler import DataHandler
            
            # Replace market feed with simulated feed
            simulated_feed = SimulatedMarketFeed(self.api)
            simulated_feed.set_simulation_speed(self.config.simulation_speed)
            
            # Load historical data for simulation
            data_handler = DataHandler(self.api)
            
            for symbol in self.config.symbols:
                # Fetch some historical data
                end_date = datetime.now()
                start_date = end_date - timedelta(days=30)
                
                historical_data = data_handler.fetch_historical_data(
                    symbol=symbol,
                    start_date=start_date.strftime('%Y-%m-%d'),
                    end_date=end_date.strftime('%Y-%m-%d'),
                    timeframe=self.config.timeframe
                )
                
                if historical_data is not None and not historical_data.empty:
                    simulated_feed.load_simulation_data(symbol, historical_data)
                    print(f"📚 Loaded simulation data for {symbol}")
            
            # Replace the market feed
            self.engine.market_feed = simulated_feed
            from .live_trading_engine import LiveDataHandler
            self.engine.data_handler = LiveDataHandler(simulated_feed, self.api)
            self.engine.risk_manager.market_feed = simulated_feed
            
            print("🎮 Simulation mode enabled")
            
        except Exception as e:
            print(f"⚠️  Error setting up simulation: {e}")
    
    def create_sample_configs(self) -> None:
        """Create sample configuration files"""
        configs = {
            'rsi_conservative.json': AutomationConfig(
                strategy_name="RSI",
                strategy_params={
                    'rsi_period': 21,
                    'rsi_oversold': 25,
                    'rsi_overbought': 75,
                    'risk_per_trade': 0.005,
                    'max_trades_per_day': 2
                },
                symbols=["CON.F.US.MNQ.U25"],
                paper_trading=True
            ),
            
            'rsi_aggressive.json': AutomationConfig(
                strategy_name="RSI",
                strategy_params={
                    'rsi_period': 10,
                    'rsi_oversold': 35,
                    'rsi_overbought': 65,
                    'risk_per_trade': 0.02,
                    'max_trades_per_day': 5
                },
                symbols=["CON.F.US.MNQ.U25"],
                paper_trading=True
            ),
            
            'ma_cross.json': AutomationConfig(
                strategy_name="MovingAverage",
                strategy_params={
                    'fast_period': 9,
                    'slow_period': 21,
                    'position_size': 1
                },
                symbols=["CON.F.US.ES.U25"],
                paper_trading=True
            )
        }
        
        for filename, config in configs.items():
            filepath = self.config_dir / filename
            with open(filepath, 'w') as f:
                json.dump(config.to_dict(), f, indent=2)
            
            print(f"📄 Created sample config: {filepath}")


# Convenience functions for quick setup
def create_rsi_automation(api_client: TopstepAPI, symbol: str = "CON.F.US.MNQ.U25",
                         rsi_params: Optional[Dict[str, Any]] = None) -> TradeAutomation:
    """
    Create RSI-based trade automation
    
    Args:
        api_client: Authenticated API client
        symbol: Trading symbol
        rsi_params: RSI strategy parameters
        
    Returns:
        Configured TradeAutomation instance
    """
    config = AutomationConfig(
        strategy_name="RSI",
        strategy_params=rsi_params or {},
        symbols=[symbol],
        paper_trading=True
    )
    
    return TradeAutomation(api_client, config)


def quick_start_rsi_automation(username: str, api_key: str, symbol: str = "CON.F.US.MNQ.U25") -> Optional[TradeAutomation]:
    """
    Quick start RSI automation with API key authentication
    
    Args:
        username: Topstep username
        api_key: Topstep API key
        symbol: Trading symbol
        
    Returns:
        Started TradeAutomation instance or None if failed
    """
    try:
        # Authenticate
        api = TopstepAPI()
        if not api.login_with_api_key(username, api_key):
            print("❌ Authentication failed")
            return None
        
        # Create automation
        automation = create_rsi_automation(api, symbol)
        
        # Start automation
        if automation.start_automation():
            print("🚀 RSI automation started successfully")
            return automation
        else:
            print("❌ Failed to start automation")
            return None
            
    except Exception as e:
        print(f"❌ Error starting automation: {e}")
        return None
