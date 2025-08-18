"""
Risk Manager for Live Trading

Provides real-time risk monitoring and controls for automated trading.
Includes position limits, daily loss limits, drawdown controls, and emergency stops.
"""

from datetime import datetime, timedelta, time
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field
from enum import Enum
import json

from .order_manager import OrderManager, LiveOrder, Position, OrderStatus
from .market_data_feed import MarketDataFeed


class RiskLevel(Enum):
    """Risk level enumeration"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class RiskEventType(Enum):
    """Risk event types"""
    POSITION_LIMIT = "position_limit"
    DAILY_LOSS_LIMIT = "daily_loss_limit"
    DRAWDOWN_LIMIT = "drawdown_limit"
    CORRELATION_LIMIT = "correlation_limit"
    VOLATILITY_SPIKE = "volatility_spike"
    MARKET_HOURS = "market_hours"
    CONNECTION_LOSS = "connection_loss"
    MANUAL_STOP = "manual_stop"


@dataclass
class RiskEvent:
    """Risk event data structure"""
    event_type: RiskEventType
    level: RiskLevel
    symbol: str
    message: str
    timestamp: datetime = field(default_factory=datetime.now)
    data: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'event_type': self.event_type.value,
            'level': self.level.value,
            'symbol': self.symbol,
            'message': self.message,
            'timestamp': self.timestamp.isoformat(),
            'data': self.data
        }


@dataclass
class RiskLimits:
    """Risk limits configuration"""
    # Position limits
    max_position_size: int = 5  # Max contracts per symbol
    max_total_positions: int = 10  # Max total open positions
    max_position_value: float = 50000.0  # Max dollar value per position
    
    # Loss limits
    daily_loss_limit: float = 1000.0  # Max daily loss
    max_drawdown_pct: float = 5.0  # Max portfolio drawdown %
    max_consecutive_losses: int = 5  # Max consecutive losing trades
    
    # Exposure limits
    max_sector_exposure: float = 0.3  # Max exposure to single sector
    max_correlation_exposure: float = 0.5  # Max exposure to correlated assets
    
    # Time limits
    trading_start_time: time = time(9, 30)  # Market open
    trading_end_time: time = time(16, 0)  # Market close
    forced_close_time: time = time(15, 55)  # Force close all positions
    
    # Volatility limits
    max_volatility_threshold: float = 0.05  # 5% volatility threshold
    min_liquidity_threshold: int = 1000  # Min volume threshold
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'max_position_size': self.max_position_size,
            'max_total_positions': self.max_total_positions,
            'max_position_value': self.max_position_value,
            'daily_loss_limit': self.daily_loss_limit,
            'max_drawdown_pct': self.max_drawdown_pct,
            'max_consecutive_losses': self.max_consecutive_losses,
            'max_sector_exposure': self.max_sector_exposure,
            'max_correlation_exposure': self.max_correlation_exposure,
            'trading_start_time': self.trading_start_time.strftime('%H:%M'),
            'trading_end_time': self.trading_end_time.strftime('%H:%M'),
            'forced_close_time': self.forced_close_time.strftime('%H:%M'),
            'max_volatility_threshold': self.max_volatility_threshold,
            'min_liquidity_threshold': self.min_liquidity_threshold
        }


class RiskManager:
    """
    Real-time risk management system
    
    Monitors positions, P&L, drawdowns, and market conditions.
    Provides automatic risk controls and emergency stop functionality.
    """
    
    def __init__(self, order_manager: OrderManager, 
                 market_feed: Optional[MarketDataFeed] = None):
        self.order_manager = order_manager
        self.market_feed = market_feed
        
        # Risk configuration
        self.limits = RiskLimits()
        self.enabled = True
        self.emergency_stop = False
        
        # Risk tracking
        self.risk_events: List[RiskEvent] = []
        self.daily_pnl = 0.0
        self.peak_equity = 0.0
        self.current_drawdown = 0.0
        self.consecutive_losses = 0
        self.last_trade_pnl = 0.0
        
        # Trading session tracking
        self.session_start_equity = 0.0
        self.session_trade_count = 0
        self.current_session_date = None
        
        # Callbacks
        self.risk_callbacks: List[Callable] = []
        self.emergency_callbacks: List[Callable] = []
        
        # Risk monitoring state
        self.last_risk_check = datetime.now()
        self.risk_check_interval = 30  # seconds
        
        # Setup order manager callbacks
        self.order_manager.add_fill_callback(self._on_order_fill)
        self.order_manager.add_position_callback(self._on_position_update)
    
    def set_risk_limits(self, limits: RiskLimits) -> None:
        """Update risk limits"""
        self.limits = limits
        print(f"🛡️  Risk limits updated")
        print(f"   Daily Loss Limit: ${limits.daily_loss_limit:,.2f}")
        print(f"   Max Drawdown: {limits.max_drawdown_pct}%")
        print(f"   Max Position Size: {limits.max_position_size}")
    
    def enable_risk_management(self, enabled: bool = True) -> None:
        """Enable/disable risk management"""
        self.enabled = enabled
        status = "ENABLED" if enabled else "DISABLED"
        print(f"🛡️  Risk management {status}")
    
    def add_risk_callback(self, callback: Callable[[RiskEvent], None]) -> None:
        """Add callback for risk events"""
        self.risk_callbacks.append(callback)
    
    def add_emergency_callback(self, callback: Callable[[], None]) -> None:
        """Add callback for emergency stops"""
        self.emergency_callbacks.append(callback)
    
    def check_pre_trade_risk(self, symbol: str, side: str, quantity: int,
                           price: Optional[float] = None) -> bool:
        """
        Check if trade is allowed based on risk limits
        
        Args:
            symbol: Trading symbol
            side: Order side (BUY/SELL)
            quantity: Order quantity
            price: Order price (if available)
            
        Returns:
            True if trade is allowed
        """
        if not self.enabled:
            return True
        
        if self.emergency_stop:
            self._trigger_risk_event(
                RiskEventType.MANUAL_STOP,
                RiskLevel.CRITICAL,
                symbol,
                "Emergency stop is active - no new trades allowed"
            )
            return False
        
        # Check trading hours
        if not self._is_trading_hours():
            self._trigger_risk_event(
                RiskEventType.MARKET_HOURS,
                RiskLevel.MEDIUM,
                symbol,
                "Outside trading hours - trade blocked"
            )
            return False
        
        # Check position limits
        if not self._check_position_limits(symbol, quantity):
            return False
        
        # Check daily loss limit
        if not self._check_daily_loss_limit():
            return False
        
        # Check drawdown limit
        if not self._check_drawdown_limit():
            return False
        
        # Check consecutive losses
        if not self._check_consecutive_losses():
            return False
        
        # Check volatility (if market feed available)
        if self.market_feed and not self._check_volatility_limits(symbol):
            return False
        
        return True
    
    def perform_risk_check(self) -> None:
        """Perform comprehensive risk check"""
        if not self.enabled:
            return
        
        current_time = datetime.now()
        
        # Update session tracking
        self._update_session_tracking()
        
        # Check if we need to force close positions
        if self._should_force_close_positions():
            self._force_close_all_positions()
        
        # Check emergency conditions
        self._check_emergency_conditions()
        
        # Update drawdown tracking
        self._update_drawdown_tracking()
        
        # Clean old risk events
        self._cleanup_old_events()
        
        self.last_risk_check = current_time
    
    def trigger_emergency_stop(self, reason: str = "Manual emergency stop") -> None:
        """Trigger emergency stop - close all positions and block new trades"""
        self.emergency_stop = True
        
        # Trigger emergency event
        self._trigger_risk_event(
            RiskEventType.MANUAL_STOP,
            RiskLevel.CRITICAL,
            "ALL",
            f"Emergency stop triggered: {reason}"
        )
        
        # Close all positions
        self._force_close_all_positions()
        
        # Trigger emergency callbacks
        for callback in self.emergency_callbacks:
            try:
                callback()
            except Exception as e:
                print(f"⚠️  Error in emergency callback: {e}")
        
        print(f"🚨 EMERGENCY STOP TRIGGERED: {reason}")
    
    def reset_emergency_stop(self) -> None:
        """Reset emergency stop"""
        self.emergency_stop = False
        print("✅ Emergency stop reset - trading resumed")
    
    def get_risk_status(self) -> Dict[str, Any]:
        """Get current risk status"""
        total_positions = len(self.order_manager.get_all_positions())
        active_orders = len(self.order_manager.get_active_orders())
        
        # Calculate current portfolio value
        portfolio_value = self._calculate_portfolio_value()
        
        # Calculate exposure
        position_exposure = self._calculate_position_exposure()
        
        return {
            'enabled': self.enabled,
            'emergency_stop': self.emergency_stop,
            'total_positions': total_positions,
            'active_orders': active_orders,
            'daily_pnl': self.daily_pnl,
            'current_drawdown': self.current_drawdown,
            'consecutive_losses': self.consecutive_losses,
            'portfolio_value': portfolio_value,
            'position_exposure': position_exposure,
            'risk_events_today': len([e for e in self.risk_events 
                                    if e.timestamp.date() == datetime.now().date()]),
            'last_risk_check': self.last_risk_check.isoformat(),
            'trading_allowed': self._is_trading_hours() and not self.emergency_stop,
            'limits': self.limits.to_dict()
        }
    
    def get_risk_events(self, hours: int = 24) -> List[RiskEvent]:
        """Get recent risk events"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        return [event for event in self.risk_events if event.timestamp >= cutoff_time]
    
    def _check_position_limits(self, symbol: str, quantity: int) -> bool:
        """Check position size limits"""
        current_position = self.order_manager.get_position(symbol)
        current_qty = current_position.quantity if current_position else 0
        
        # Check per-symbol position limit
        new_position_size = abs(current_qty + quantity)
        if new_position_size > self.limits.max_position_size:
            self._trigger_risk_event(
                RiskEventType.POSITION_LIMIT,
                RiskLevel.HIGH,
                symbol,
                f"Position size limit exceeded: {new_position_size} > {self.limits.max_position_size}"
            )
            return False
        
        # Check total positions limit
        total_positions = len([p for p in self.order_manager.get_all_positions().values() 
                             if p.quantity != 0])
        if total_positions >= self.limits.max_total_positions:
            self._trigger_risk_event(
                RiskEventType.POSITION_LIMIT,
                RiskLevel.HIGH,
                symbol,
                f"Total positions limit exceeded: {total_positions} >= {self.limits.max_total_positions}"
            )
            return False
        
        return True
    
    def _check_daily_loss_limit(self) -> bool:
        """Check daily loss limit"""
        if self.daily_pnl <= -self.limits.daily_loss_limit:
            self._trigger_risk_event(
                RiskEventType.DAILY_LOSS_LIMIT,
                RiskLevel.CRITICAL,
                "ALL",
                f"Daily loss limit reached: ${self.daily_pnl:.2f} <= ${-self.limits.daily_loss_limit:.2f}"
            )
            return False
        return True
    
    def _check_drawdown_limit(self) -> bool:
        """Check drawdown limit"""
        if self.current_drawdown >= self.limits.max_drawdown_pct:
            self._trigger_risk_event(
                RiskEventType.DRAWDOWN_LIMIT,
                RiskLevel.CRITICAL,
                "ALL",
                f"Drawdown limit exceeded: {self.current_drawdown:.2f}% >= {self.limits.max_drawdown_pct}%"
            )
            return False
        return True
    
    def _check_consecutive_losses(self) -> bool:
        """Check consecutive losses limit"""
        if self.consecutive_losses >= self.limits.max_consecutive_losses:
            self._trigger_risk_event(
                RiskEventType.DAILY_LOSS_LIMIT,
                RiskLevel.HIGH,
                "ALL",
                f"Consecutive losses limit reached: {self.consecutive_losses} >= {self.limits.max_consecutive_losses}"
            )
            return False
        return True
    
    def _check_volatility_limits(self, symbol: str) -> bool:
        """Check volatility limits"""
        try:
            # Get recent price data
            bars = self.market_feed.get_latest_bars(symbol, 20)
            if len(bars) < 10:
                return True  # Not enough data
            
            # Calculate volatility (simple method)
            returns = bars['close'].pct_change().dropna()
            volatility = returns.std()
            
            if volatility > self.limits.max_volatility_threshold:
                self._trigger_risk_event(
                    RiskEventType.VOLATILITY_SPIKE,
                    RiskLevel.HIGH,
                    symbol,
                    f"High volatility detected: {volatility:.4f} > {self.limits.max_volatility_threshold:.4f}"
                )
                return False
                
        except Exception as e:
            print(f"⚠️  Error checking volatility for {symbol}: {e}")
        
        return True
    
    def _is_trading_hours(self) -> bool:
        """Check if current time is within trading hours"""
        current_time = datetime.now().time()
        return (self.limits.trading_start_time <= current_time <= self.limits.trading_end_time)
    
    def _should_force_close_positions(self) -> bool:
        """Check if positions should be force closed"""
        current_time = datetime.now().time()
        return current_time >= self.limits.forced_close_time
    
    def _force_close_all_positions(self) -> None:
        """Force close all open positions"""
        positions = self.order_manager.get_all_positions()
        
        for symbol, position in positions.items():
            if position.quantity != 0:
                # Cancel any open orders first
                active_orders = self.order_manager.get_active_orders(symbol)
                for order in active_orders:
                    self.order_manager.cancel_order(order.order_id)
                
                # Create market order to close position
                from ..backtesting.portfolio import OrderSide, OrderType
                side = OrderSide.SELL if position.quantity > 0 else OrderSide.BUY
                
                close_order = self.order_manager.create_order(
                    symbol=symbol,
                    side=side,
                    quantity=abs(position.quantity),
                    order_type=OrderType.MARKET,
                    strategy_name="RiskManager",
                    notes="Force close by risk manager"
                )
                
                self.order_manager.submit_order(close_order)
                
                print(f"🚨 Force closing position: {symbol} ({position.quantity})")
    
    def _update_session_tracking(self) -> None:
        """Update daily session tracking"""
        current_date = datetime.now().date()
        
        if self.current_session_date != current_date:
            # New trading session
            self.current_session_date = current_date
            self.session_start_equity = self._calculate_portfolio_value()
            self.session_trade_count = 0
            self.daily_pnl = 0.0
            
            print(f"📅 New trading session: {current_date}")
    
    def _update_drawdown_tracking(self) -> None:
        """Update drawdown tracking"""
        current_equity = self._calculate_portfolio_value()
        
        # Update peak equity
        if current_equity > self.peak_equity:
            self.peak_equity = current_equity
        
        # Calculate current drawdown
        if self.peak_equity > 0:
            self.current_drawdown = ((self.peak_equity - current_equity) / self.peak_equity) * 100
        else:
            self.current_drawdown = 0.0
    
    def _calculate_portfolio_value(self) -> float:
        """Calculate total portfolio value"""
        total_value = 0.0
        
        # Add cash (if available from order manager)
        # This would need to be implemented in OrderManager
        
        # Add position values
        positions = self.order_manager.get_all_positions()
        for position in positions.values():
            total_value += position.market_value
        
        return total_value
    
    def _calculate_position_exposure(self) -> Dict[str, float]:
        """Calculate position exposure by symbol"""
        positions = self.order_manager.get_all_positions()
        total_value = self._calculate_portfolio_value()
        
        exposure = {}
        for symbol, position in positions.items():
            if total_value > 0:
                exposure[symbol] = (position.market_value / total_value) * 100
            else:
                exposure[symbol] = 0.0
        
        return exposure
    
    def _check_emergency_conditions(self) -> None:
        """Check for conditions that warrant emergency stop"""
        # Check critical drawdown
        if self.current_drawdown >= (self.limits.max_drawdown_pct * 1.5):
            self.trigger_emergency_stop(f"Critical drawdown: {self.current_drawdown:.2f}%")
            return
        
        # Check critical daily loss
        critical_loss = self.limits.daily_loss_limit * 1.5
        if self.daily_pnl <= -critical_loss:
            self.trigger_emergency_stop(f"Critical daily loss: ${self.daily_pnl:.2f}")
            return
    
    def _on_order_fill(self, order: LiveOrder) -> None:
        """Handle order fill for risk tracking"""
        if order.status == OrderStatus.FILLED:
            # Update trade count
            self.session_trade_count += 1
            
            # Calculate trade P&L (simplified)
            # This would need more sophisticated P&L calculation
            # based on position changes
            
            # Update consecutive losses tracking
            # This would need actual P&L calculation
            pass
    
    def _on_position_update(self, symbol: str, position: Position) -> None:
        """Handle position update for risk tracking"""
        # Update daily P&L
        self.daily_pnl += position.unrealized_pnl
    
    def _trigger_risk_event(self, event_type: RiskEventType, level: RiskLevel,
                           symbol: str, message: str, data: Optional[Dict] = None) -> None:
        """Trigger a risk event"""
        event = RiskEvent(
            event_type=event_type,
            level=level,
            symbol=symbol,
            message=message,
            data=data or {}
        )
        
        self.risk_events.append(event)
        
        # Trigger callbacks
        for callback in self.risk_callbacks:
            try:
                callback(event)
            except Exception as e:
                print(f"⚠️  Error in risk callback: {e}")
        
        # Print risk event
        level_emoji = {
            RiskLevel.LOW: "ℹ️",
            RiskLevel.MEDIUM: "⚠️",
            RiskLevel.HIGH: "🔴",
            RiskLevel.CRITICAL: "🚨"
        }
        
        print(f"{level_emoji[level]} RISK EVENT [{level.value.upper()}]: {message}")
    
    def _cleanup_old_events(self, hours: int = 48) -> None:
        """Remove old risk events"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        self.risk_events = [e for e in self.risk_events if e.timestamp >= cutoff_time]
    
    def export_risk_log(self, filepath: str) -> None:
        """Export risk events to JSON file"""
        events_data = [event.to_dict() for event in self.risk_events]
        
        with open(filepath, 'w') as f:
            json.dump({
                'export_time': datetime.now().isoformat(),
                'risk_status': self.get_risk_status(),
                'events': events_data
            }, f, indent=2)
        
        print(f"📁 Exported risk log to {filepath}")
    
    def load_risk_limits_from_file(self, filepath: str) -> None:
        """Load risk limits from JSON file"""
        try:
            with open(filepath, 'r') as f:
                data = json.load(f)
            
            # Create RiskLimits object from data
            limits = RiskLimits()
            for key, value in data.items():
                if hasattr(limits, key):
                    if key.endswith('_time'):
                        # Parse time strings
                        setattr(limits, key, datetime.strptime(value, '%H:%M').time())
                    else:
                        setattr(limits, key, value)
            
            self.set_risk_limits(limits)
            print(f"📋 Loaded risk limits from {filepath}")
            
        except Exception as e:
            print(f"❌ Error loading risk limits: {e}")
