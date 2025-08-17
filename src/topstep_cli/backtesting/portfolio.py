"""
Portfolio Management for Backtesting
Handles positions, orders, and P&L tracking
"""

import pandas as pd
from datetime import datetime
from typing import Dict, List, Optional, Union
from enum import Enum


class OrderSide(Enum):
    BUY = "BUY"
    SELL = "SELL"


class OrderType(Enum):
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    STOP = "STOP"
    STOP_LIMIT = "STOP_LIMIT"


class OrderStatus(Enum):
    PENDING = "PENDING"
    FILLED = "FILLED"
    CANCELLED = "CANCELLED"
    REJECTED = "REJECTED"


class Order:
    """Represents a trading order"""
    
    def __init__(self, order_id: str, symbol: str, side: OrderSide, 
                 quantity: int, order_type: OrderType, price: Optional[float] = None,
                 stop_price: Optional[float] = None, timestamp: Optional[datetime] = None):
        self.order_id = order_id
        self.symbol = symbol
        self.side = side
        self.quantity = quantity
        self.order_type = order_type
        self.price = price
        self.stop_price = stop_price
        self.timestamp = timestamp or datetime.now()
        self.status = OrderStatus.PENDING
        self.filled_quantity = 0
        self.filled_price = 0.0
        self.fill_timestamp = None


class Position:
    """Represents a trading position"""
    
    def __init__(self, symbol: str):
        self.symbol = symbol
        self.quantity = 0
        self.avg_price = 0.0
        self.unrealized_pnl = 0.0
        self.realized_pnl = 0.0
        self.total_cost = 0.0
        
    def add_fill(self, quantity: int, price: float):
        """Add a fill to the position"""
        if self.quantity == 0:
            # New position
            self.quantity = quantity
            self.avg_price = price
            self.total_cost = quantity * price
        elif (self.quantity > 0 and quantity > 0) or (self.quantity < 0 and quantity < 0):
            # Adding to existing position
            new_total_cost = self.total_cost + (quantity * price)
            new_quantity = self.quantity + quantity
            if new_quantity != 0:
                self.avg_price = new_total_cost / new_quantity
            self.quantity = new_quantity
            self.total_cost = new_total_cost
        else:
            # Reducing or closing position
            if abs(quantity) >= abs(self.quantity):
                # Closing or reversing position
                close_quantity = self.quantity
                close_pnl = -close_quantity * (price - self.avg_price)
                self.realized_pnl += close_pnl
                
                remaining_quantity = quantity + close_quantity
                if remaining_quantity != 0:
                    # Reversing position
                    self.quantity = remaining_quantity
                    self.avg_price = price
                    self.total_cost = remaining_quantity * price
                else:
                    # Fully closed
                    self.quantity = 0
                    self.avg_price = 0.0
                    self.total_cost = 0.0
            else:
                # Partially closing
                close_pnl = -quantity * (price - self.avg_price)
                self.realized_pnl += close_pnl
                self.quantity += quantity
                self.total_cost += quantity * price
    
    def update_unrealized_pnl(self, current_price: float):
        """Update unrealized P&L based on current market price"""
        if self.quantity != 0:
            self.unrealized_pnl = self.quantity * (current_price - self.avg_price)
        else:
            self.unrealized_pnl = 0.0
    
    def get_total_pnl(self) -> float:
        """Get total P&L (realized + unrealized)"""
        return self.realized_pnl + self.unrealized_pnl


class Portfolio:
    """
    Portfolio management for backtesting
    Handles positions, orders, and P&L tracking
    """
    
    def __init__(self, initial_capital: float = 100000.0):
        self.initial_capital = initial_capital
        self.cash = initial_capital
        self.positions: Dict[str, Position] = {}
        self.orders: Dict[str, Order] = {}
        self.filled_orders: List[Order] = []
        self.trades: List[Dict] = []
        self.equity_curve: List[Dict] = []
        self.order_counter = 0
        
        # Point values for different instruments
        self.point_values = {
            "NQ": 20,
            "ES": 50,
            "CL": 10,
            "GC": 10,
            "YM": 5,
            "RTY": 50
        }
    
    def get_point_value(self, symbol: str) -> float:
        """Get point value for a symbol"""
        # Extract base symbol (e.g., "NQ" from "CON.F.US.NQ.U25")
        for base_symbol in self.point_values:
            if base_symbol in symbol.upper():
                return self.point_values[base_symbol]
        return 1.0  # Default point value
    
    def place_order(self, symbol: str, side: OrderSide, quantity: int, 
                   order_type: OrderType = OrderType.MARKET, 
                   price: Optional[float] = None, 
                   stop_price: Optional[float] = None,
                   timestamp: Optional[datetime] = None) -> str:
        """
        Place a trading order
        
        Args:
            symbol: Trading symbol
            side: Order side (BUY/SELL)
            quantity: Order quantity
            order_type: Order type
            price: Limit price (for LIMIT orders)
            stop_price: Stop price (for STOP orders)
            timestamp: Order timestamp
            
        Returns:
            Order ID
        """
        self.order_counter += 1
        order_id = f"ORDER_{self.order_counter:06d}"
        
        order = Order(
            order_id=order_id,
            symbol=symbol,
            side=side,
            quantity=quantity,
            order_type=order_type,
            price=price,
            stop_price=stop_price,
            timestamp=timestamp
        )
        
        self.orders[order_id] = order
        return order_id
    
    def process_orders(self, symbol: str, current_bar: pd.Series) -> List[str]:
        """
        Process pending orders against current market data
        
        Args:
            symbol: Trading symbol
            current_bar: Current market bar with OHLC data
            
        Returns:
            List of filled order IDs
        """
        filled_orders = []
        
        for order_id, order in list(self.orders.items()):
            if order.symbol != symbol or order.status != OrderStatus.PENDING:
                continue
                
            filled = False
            fill_price = None
            
            # Check if order can be filled
            if order.order_type == OrderType.MARKET:
                # Market orders fill at open price
                fill_price = current_bar['open']
                filled = True
                
            elif order.order_type == OrderType.LIMIT:
                if order.side == OrderSide.BUY:
                    # Buy limit: fill if low <= limit_price
                    if current_bar['low'] <= order.price:
                        fill_price = min(order.price, current_bar['open'])
                        filled = True
                else:
                    # Sell limit: fill if high >= limit_price
                    if current_bar['high'] >= order.price:
                        fill_price = max(order.price, current_bar['open'])
                        filled = True
                        
            elif order.order_type == OrderType.STOP:
                if order.side == OrderSide.BUY:
                    # Buy stop: fill if high >= stop_price
                    if current_bar['high'] >= order.stop_price:
                        fill_price = max(order.stop_price, current_bar['open'])
                        filled = True
                else:
                    # Sell stop: fill if low <= stop_price
                    if current_bar['low'] <= order.stop_price:
                        fill_price = min(order.stop_price, current_bar['open'])
                        filled = True
            
            if filled and fill_price is not None:
                # Fill the order
                order.status = OrderStatus.FILLED
                order.filled_quantity = order.quantity
                order.filled_price = fill_price
                order.fill_timestamp = current_bar.name
                
                # Update position
                self._update_position(order)
                
                # Record trade
                self._record_trade(order)
                
                # Move to filled orders
                self.filled_orders.append(order)
                del self.orders[order_id]
                filled_orders.append(order_id)
        
        return filled_orders
    
    def _update_position(self, order: Order):
        """Update position based on filled order"""
        if order.symbol not in self.positions:
            self.positions[order.symbol] = Position(order.symbol)
        
        position = self.positions[order.symbol]
        
        # Convert order to position quantity (BUY = positive, SELL = negative)
        quantity = order.filled_quantity if order.side == OrderSide.BUY else -order.filled_quantity
        
        position.add_fill(quantity, order.filled_price)
        
        # Update cash (account for point value)
        point_value = self.get_point_value(order.symbol)
        trade_value = quantity * order.filled_price * point_value
        self.cash -= trade_value
    
    def _record_trade(self, order: Order):
        """Record trade details"""
        point_value = self.get_point_value(order.symbol)
        quantity = order.filled_quantity if order.side == OrderSide.BUY else -order.filled_quantity
        
        trade = {
            'timestamp': order.fill_timestamp,
            'symbol': order.symbol,
            'side': order.side.value,
            'quantity': order.filled_quantity,
            'price': order.filled_price,
            'value': quantity * order.filled_price * point_value,
            'order_id': order.order_id
        }
        
        self.trades.append(trade)
    
    def update_portfolio(self, symbol: str, current_price: float, timestamp: datetime):
        """Update portfolio with current market prices"""
        if symbol in self.positions:
            self.positions[symbol].update_unrealized_pnl(current_price)
        
        # Record equity curve
        total_value = self.get_total_value()
        self.equity_curve.append({
            'timestamp': timestamp,
            'total_value': total_value,
            'cash': self.cash,
            'unrealized_pnl': self.get_unrealized_pnl(),
            'realized_pnl': self.get_realized_pnl()
        })
    
    def get_position(self, symbol: str) -> Optional[Position]:
        """Get position for a symbol"""
        return self.positions.get(symbol)
    
    def get_total_value(self) -> float:
        """Get total portfolio value"""
        return self.cash + self.get_unrealized_pnl()
    
    def get_unrealized_pnl(self) -> float:
        """Get total unrealized P&L"""
        return sum(pos.unrealized_pnl for pos in self.positions.values())
    
    def get_realized_pnl(self) -> float:
        """Get total realized P&L"""
        return sum(pos.realized_pnl for pos in self.positions.values())
    
    def get_total_pnl(self) -> float:
        """Get total P&L"""
        return self.get_realized_pnl() + self.get_unrealized_pnl()
    
    def get_return(self) -> float:
        """Get total return percentage"""
        return (self.get_total_value() - self.initial_capital) / self.initial_capital * 100
    
    def cancel_order(self, order_id: str) -> bool:
        """Cancel a pending order"""
        if order_id in self.orders:
            self.orders[order_id].status = OrderStatus.CANCELLED
            del self.orders[order_id]
            return True
        return False
    
    def get_open_orders(self, symbol: Optional[str] = None) -> List[Order]:
        """Get open orders, optionally filtered by symbol"""
        orders = [order for order in self.orders.values() 
                 if order.status == OrderStatus.PENDING]
        
        if symbol:
            orders = [order for order in orders if order.symbol == symbol]
            
        return orders
    
    def close_position(self, symbol: str, current_price: float, timestamp: datetime) -> Optional[str]:
        """Close entire position for a symbol"""
        if symbol not in self.positions:
            return None
            
        position = self.positions[symbol]
        if position.quantity == 0:
            return None
        
        # Determine order side (opposite of position)
        side = OrderSide.SELL if position.quantity > 0 else OrderSide.BUY
        quantity = abs(position.quantity)
        
        # Place market order to close
        order_id = self.place_order(
            symbol=symbol,
            side=side,
            quantity=quantity,
            order_type=OrderType.MARKET,
            timestamp=timestamp
        )
        
        return order_id
    
    def get_trade_history(self) -> List[Dict]:
        """Get list of all executed trades"""
        return self.trades.copy()
    
    def get_equity_curve(self) -> List[Dict]:
        """Get equity curve data"""
        return self.equity_curve.copy()
