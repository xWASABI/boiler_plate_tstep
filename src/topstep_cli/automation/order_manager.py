"""
Order Manager for Live Trading

Handles order creation, execution, and management for automated trading.
Integrates with Topstep API for live order placement and monitoring.
"""

import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field
from enum import Enum
from threading import Lock
import json

from ..api_client import TopstepAPI
from ..backtesting.portfolio import OrderSide, OrderType


class OrderStatus(Enum):
    """Order status enumeration"""
    PENDING = "pending"
    SUBMITTED = "submitted"
    PARTIALLY_FILLED = "partially_filled"
    FILLED = "filled"
    CANCELLED = "cancelled"
    REJECTED = "rejected"
    EXPIRED = "expired"


@dataclass 
class LiveOrder:
    """Live trading order"""
    order_id: str
    symbol: str
    side: OrderSide
    quantity: int
    order_type: OrderType
    status: OrderStatus = OrderStatus.PENDING
    
    # Pricing
    price: Optional[float] = None
    stop_price: Optional[float] = None
    
    # Execution details
    filled_quantity: int = 0
    avg_fill_price: Optional[float] = None
    commission: float = 0.0
    
    # Timestamps
    created_at: datetime = field(default_factory=datetime.now)
    submitted_at: Optional[datetime] = None
    filled_at: Optional[datetime] = None
    cancelled_at: Optional[datetime] = None
    
    # API tracking
    exchange_order_id: Optional[str] = None
    parent_order_id: Optional[str] = None  # For bracket orders
    
    # Metadata
    strategy_name: Optional[str] = None
    notes: str = ""
    
    @property
    def is_active(self) -> bool:
        """Check if order is still active"""
        return self.status in [OrderStatus.PENDING, OrderStatus.SUBMITTED, OrderStatus.PARTIALLY_FILLED]
    
    @property
    def is_complete(self) -> bool:
        """Check if order is complete (filled or cancelled)"""
        return self.status in [OrderStatus.FILLED, OrderStatus.CANCELLED, OrderStatus.REJECTED, OrderStatus.EXPIRED]
    
    @property
    def remaining_quantity(self) -> int:
        """Get remaining unfilled quantity"""
        return self.quantity - self.filled_quantity
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return {
            'order_id': self.order_id,
            'symbol': self.symbol,
            'side': self.side.value,
            'quantity': self.quantity,
            'order_type': self.order_type.value,
            'status': self.status.value,
            'price': self.price,
            'stop_price': self.stop_price,
            'filled_quantity': self.filled_quantity,
            'avg_fill_price': self.avg_fill_price,
            'commission': self.commission,
            'created_at': self.created_at.isoformat(),
            'submitted_at': self.submitted_at.isoformat() if self.submitted_at else None,
            'filled_at': self.filled_at.isoformat() if self.filled_at else None,
            'cancelled_at': self.cancelled_at.isoformat() if self.cancelled_at else None,
            'exchange_order_id': self.exchange_order_id,
            'parent_order_id': self.parent_order_id,
            'strategy_name': self.strategy_name,
            'notes': self.notes
        }


@dataclass
class Position:
    """Current position information"""
    symbol: str
    quantity: int
    avg_price: float
    unrealized_pnl: float = 0.0
    realized_pnl: float = 0.0
    market_value: float = 0.0
    last_updated: datetime = field(default_factory=datetime.now)


class OrderManager:
    """
    Order management system for live trading
    
    Handles order creation, submission, tracking, and position management.
    Integrates with Topstep API for live order execution.
    """
    
    def __init__(self, api_client: TopstepAPI, account_id: Optional[str] = None):
        self.api = api_client
        self.account_id = account_id
        
        # Order tracking
        self.orders: Dict[str, LiveOrder] = {}
        self.positions: Dict[str, Position] = {}
        self.order_lock = Lock()
        
        # Callbacks
        self.order_callbacks: List[Callable] = []
        self.fill_callbacks: List[Callable] = []
        self.position_callbacks: List[Callable] = []
        
        # Configuration
        self.enable_paper_trading = False
        self.max_orders_per_symbol = 10
        self.order_timeout_seconds = 3600  # 1 hour
        
        # Statistics
        self.total_trades = 0
        self.total_commission = 0.0
        
    def set_paper_trading(self, enabled: bool) -> None:
        """Enable/disable paper trading mode"""
        self.enable_paper_trading = enabled
        mode = "PAPER" if enabled else "LIVE"
        print(f"📋 Trading mode set to: {mode}")
    
    def add_order_callback(self, callback: Callable[[LiveOrder], None]) -> None:
        """Add callback for order status updates"""
        self.order_callbacks.append(callback)
    
    def add_fill_callback(self, callback: Callable[[LiveOrder], None]) -> None:
        """Add callback for order fills"""
        self.fill_callbacks.append(callback)
    
    def add_position_callback(self, callback: Callable[[str, Position], None]) -> None:
        """Add callback for position updates"""
        self.position_callbacks.append(callback)
    
    def create_order(self, symbol: str, side: OrderSide, quantity: int,
                    order_type: OrderType, price: Optional[float] = None,
                    stop_price: Optional[float] = None, strategy_name: Optional[str] = None,
                    notes: str = "") -> LiveOrder:
        """
        Create a new order
        
        Args:
            symbol: Trading symbol
            side: Order side (BUY/SELL)
            quantity: Order quantity
            order_type: Order type (MARKET/LIMIT/STOP)
            price: Limit price (for limit orders)
            stop_price: Stop price (for stop orders)
            strategy_name: Name of strategy placing order
            notes: Additional notes
            
        Returns:
            Created LiveOrder object
        """
        # Generate unique order ID
        order_id = str(uuid.uuid4())
        
        # Validate order
        self._validate_order(symbol, side, quantity, order_type, price, stop_price)
        
        # Create order object
        order = LiveOrder(
            order_id=order_id,
            symbol=symbol,
            side=side,
            quantity=quantity,
            order_type=order_type,
            price=price,
            stop_price=stop_price,
            strategy_name=strategy_name,
            notes=notes
        )
        
        with self.order_lock:
            self.orders[order_id] = order
        
        print(f"📝 Created order: {symbol} {side.value} {quantity} @ {price or 'Market'}")
        return order
    
    def submit_order(self, order: LiveOrder) -> bool:
        """
        Submit order to exchange
        
        Args:
            order: Order to submit
            
        Returns:
            True if submission successful
        """
        if order.status != OrderStatus.PENDING:
            print(f"❌ Order {order.order_id} already submitted or completed")
            return False
        
        try:
            if self.enable_paper_trading:
                # Paper trading simulation
                success = self._simulate_order_submission(order)
            else:
                # Live trading
                success = self._submit_live_order(order)
            
            if success:
                order.status = OrderStatus.SUBMITTED
                order.submitted_at = datetime.now()
                self._trigger_order_callbacks(order)
                print(f"✅ Order submitted: {order.order_id}")
            else:
                order.status = OrderStatus.REJECTED
                print(f"❌ Order rejected: {order.order_id}")
            
            return success
            
        except Exception as e:
            print(f"❌ Error submitting order {order.order_id}: {e}")
            order.status = OrderStatus.REJECTED
            return False
    
    def cancel_order(self, order_id: str) -> bool:
        """
        Cancel an order
        
        Args:
            order_id: Order ID to cancel
            
        Returns:
            True if cancellation successful
        """
        with self.order_lock:
            if order_id not in self.orders:
                print(f"❌ Order {order_id} not found")
                return False
            
            order = self.orders[order_id]
            
            if not order.is_active:
                print(f"⚠️  Order {order_id} is not active")
                return False
        
        try:
            if self.enable_paper_trading:
                success = True  # Paper trading always succeeds
            else:
                success = self._cancel_live_order(order)
            
            if success:
                order.status = OrderStatus.CANCELLED
                order.cancelled_at = datetime.now()
                self._trigger_order_callbacks(order)
                print(f"❌ Order cancelled: {order_id}")
            
            return success
            
        except Exception as e:
            print(f"❌ Error cancelling order {order_id}: {e}")
            return False
    
    def get_order(self, order_id: str) -> Optional[LiveOrder]:
        """Get order by ID"""
        with self.order_lock:
            return self.orders.get(order_id)
    
    def get_orders(self, symbol: Optional[str] = None, 
                  status: Optional[OrderStatus] = None) -> List[LiveOrder]:
        """
        Get orders with optional filtering
        
        Args:
            symbol: Filter by symbol
            status: Filter by status
            
        Returns:
            List of matching orders
        """
        with self.order_lock:
            orders = list(self.orders.values())
        
        if symbol:
            orders = [o for o in orders if o.symbol == symbol]
        
        if status:
            orders = [o for o in orders if o.status == status]
        
        return orders
    
    def get_active_orders(self, symbol: Optional[str] = None) -> List[LiveOrder]:
        """Get all active orders"""
        return [o for o in self.get_orders(symbol) if o.is_active]
    
    def get_position(self, symbol: str) -> Optional[Position]:
        """Get current position for symbol"""
        return self.positions.get(symbol)
    
    def get_all_positions(self) -> Dict[str, Position]:
        """Get all current positions"""
        return self.positions.copy()
    
    def update_positions(self, current_prices: Dict[str, float]) -> None:
        """
        Update position values with current market prices
        
        Args:
            current_prices: Dictionary of symbol -> current price
        """
        for symbol, position in self.positions.items():
            if symbol in current_prices:
                current_price = current_prices[symbol]
                
                # Calculate unrealized P&L
                if position.quantity != 0:
                    price_diff = current_price - position.avg_price
                    position.unrealized_pnl = price_diff * position.quantity
                    position.market_value = current_price * abs(position.quantity)
                else:
                    position.unrealized_pnl = 0.0
                    position.market_value = 0.0
                
                position.last_updated = datetime.now()
                
                # Trigger position callbacks
                for callback in self.position_callbacks:
                    try:
                        callback(symbol, position)
                    except Exception as e:
                        print(f"⚠️  Error in position callback: {e}")
    
    def _validate_order(self, symbol: str, side: OrderSide, quantity: int,
                       order_type: OrderType, price: Optional[float],
                       stop_price: Optional[float]) -> None:
        """Validate order parameters"""
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        
        if order_type == OrderType.LIMIT and price is None:
            raise ValueError("Limit orders require a price")
        
        if order_type == OrderType.STOP and stop_price is None:
            raise ValueError("Stop orders require a stop price")
        
        # Check max orders per symbol
        active_orders = len(self.get_active_orders(symbol))
        if active_orders >= self.max_orders_per_symbol:
            raise ValueError(f"Maximum {self.max_orders_per_symbol} orders per symbol exceeded")
    
    def _simulate_order_submission(self, order: LiveOrder) -> bool:
        """Simulate order submission for paper trading"""
        # For market orders, simulate immediate fill
        if order.order_type == OrderType.MARKET:
            # Simulate fill with current market price
            simulated_price = order.price or 100.0  # Default price if not provided
            self._simulate_order_fill(order, order.quantity, simulated_price)
        
        return True
    
    def _simulate_order_fill(self, order: LiveOrder, fill_qty: int, fill_price: float) -> None:
        """Simulate order fill for paper trading"""
        order.filled_quantity += fill_qty
        order.avg_fill_price = fill_price
        
        if order.filled_quantity >= order.quantity:
            order.status = OrderStatus.FILLED
            order.filled_at = datetime.now()
        else:
            order.status = OrderStatus.PARTIALLY_FILLED
        
        # Update position
        self._update_position_from_fill(order, fill_qty, fill_price)
        
        # Trigger callbacks
        self._trigger_fill_callbacks(order)
        self._trigger_order_callbacks(order)
        
        print(f"🎯 Simulated fill: {order.symbol} {fill_qty} @ {fill_price:.2f}")
    
    def _submit_live_order(self, order: LiveOrder) -> bool:
        """Submit order to live trading API"""
        try:
            # Prepare order payload for Topstep API
            payload = {
                'symbol': order.symbol,
                'side': order.side.value.lower(),
                'quantity': order.quantity,
                'orderType': order.order_type.value.lower(),
                'timeInForce': 'GTC'  # Good Till Cancelled
            }
            
            # Add price fields based on order type
            if order.order_type == OrderType.LIMIT:
                payload['price'] = order.price
            elif order.order_type == OrderType.STOP:
                payload['stopPrice'] = order.stop_price
            
            # Submit to API
            response = self.api.make_authenticated_request(
                'POST',
                '/api/Trading/placeOrder',
                json=payload
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    order.exchange_order_id = data.get('orderId')
                    return True
                else:
                    print(f"❌ Order rejected by exchange: {data.get('message', 'Unknown error')}")
                    return False
            else:
                print(f"❌ API request failed: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Error submitting live order: {e}")
            return False
    
    def _cancel_live_order(self, order: LiveOrder) -> bool:
        """Cancel order via live trading API"""
        try:
            if not order.exchange_order_id:
                print(f"❌ No exchange order ID for {order.order_id}")
                return False
            
            response = self.api.make_authenticated_request(
                'DELETE',
                f'/api/Trading/cancelOrder/{order.exchange_order_id}'
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get('success', False)
            else:
                print(f"❌ Cancel request failed: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Error cancelling live order: {e}")
            return False
    
    def _update_position_from_fill(self, order: LiveOrder, fill_qty: int, fill_price: float) -> None:
        """Update position based on order fill"""
        symbol = order.symbol
        
        if symbol not in self.positions:
            self.positions[symbol] = Position(
                symbol=symbol,
                quantity=0,
                avg_price=0.0
            )
        
        position = self.positions[symbol]
        
        # Calculate new position
        if order.side == OrderSide.BUY:
            new_qty = position.quantity + fill_qty
        else:  # SELL
            new_qty = position.quantity - fill_qty
        
        # Update position
        if new_qty == 0:
            # Position closed
            position.quantity = 0
            position.avg_price = 0.0
        elif (position.quantity >= 0 and new_qty >= 0) or (position.quantity <= 0 and new_qty <= 0):
            # Same side, update average price
            total_cost = (position.quantity * position.avg_price) + (fill_qty * fill_price)
            position.quantity = new_qty
            position.avg_price = total_cost / new_qty if new_qty != 0 else 0.0
        else:
            # Position reversal
            position.quantity = new_qty
            position.avg_price = fill_price
        
        position.last_updated = datetime.now()
        
        # Update statistics
        self.total_trades += 1
        
        print(f"📊 Position updated: {symbol} = {position.quantity} @ {position.avg_price:.2f}")
    
    def _trigger_order_callbacks(self, order: LiveOrder) -> None:
        """Trigger order status callbacks"""
        for callback in self.order_callbacks:
            try:
                callback(order)
            except Exception as e:
                print(f"⚠️  Error in order callback: {e}")
    
    def _trigger_fill_callbacks(self, order: LiveOrder) -> None:
        """Trigger order fill callbacks"""
        for callback in self.fill_callbacks:
            try:
                callback(order)
            except Exception as e:
                print(f"⚠️  Error in fill callback: {e}")
    
    def get_order_statistics(self) -> Dict[str, Any]:
        """Get order and trading statistics"""
        with self.order_lock:
            total_orders = len(self.orders)
            filled_orders = len([o for o in self.orders.values() if o.status == OrderStatus.FILLED])
            cancelled_orders = len([o for o in self.orders.values() if o.status == OrderStatus.CANCELLED])
            active_orders = len([o for o in self.orders.values() if o.is_active])
        
        return {
            'total_orders': total_orders,
            'filled_orders': filled_orders,
            'cancelled_orders': cancelled_orders,
            'active_orders': active_orders,
            'total_trades': self.total_trades,
            'total_commission': self.total_commission,
            'fill_rate': (filled_orders / total_orders * 100) if total_orders > 0 else 0
        }
    
    def export_orders(self, filepath: str) -> None:
        """Export orders to JSON file"""
        with self.order_lock:
            orders_data = [order.to_dict() for order in self.orders.values()]
        
        with open(filepath, 'w') as f:
            json.dump(orders_data, f, indent=2)
        
        print(f"📁 Exported {len(orders_data)} orders to {filepath}")
    
    def cleanup_old_orders(self, hours: int = 24) -> int:
        """
        Remove old completed orders from memory
        
        Args:
            hours: Age threshold in hours
            
        Returns:
            Number of orders removed
        """
        cutoff_time = datetime.now() - timedelta(hours=hours)
        removed_count = 0
        
        with self.order_lock:
            orders_to_remove = []
            for order_id, order in self.orders.items():
                if order.is_complete and order.created_at < cutoff_time:
                    orders_to_remove.append(order_id)
            
            for order_id in orders_to_remove:
                del self.orders[order_id]
                removed_count += 1
        
        if removed_count > 0:
            print(f"🧹 Cleaned up {removed_count} old orders")
        
        return removed_count
