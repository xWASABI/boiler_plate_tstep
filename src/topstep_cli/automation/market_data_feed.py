"""
Market Data Feed for Live Trading

Provides real-time market data integration for trading automation.
Handles data streaming, buffering, and conversion to strategy-compatible formats.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Callable, Any
from threading import Thread, Lock
import time
import queue
from dataclasses import dataclass

from ..api_client import TopstepAPI


@dataclass
class MarketBar:
    """Market bar data structure"""
    symbol: str
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: int
    
    def to_series(self) -> pd.Series:
        """Convert to pandas Series for strategy compatibility"""
        return pd.Series({
            'open': self.open,
            'high': self.high,
            'low': self.low,
            'close': self.close,
            'volume': self.volume
        }, name=self.timestamp)


@dataclass
class MarketTick:
    """Market tick data structure"""
    symbol: str
    timestamp: datetime
    price: float
    size: int
    bid: Optional[float] = None
    ask: Optional[float] = None


class MarketDataFeed:
    """
    Real-time market data feed for live trading
    
    Manages data subscriptions, buffering, and provides
    historical and real-time data to trading strategies.
    """
    
    def __init__(self, api_client: TopstepAPI):
        self.api = api_client
        self.subscriptions: Dict[str, Dict] = {}
        self.data_buffers: Dict[str, List[MarketBar]] = {}
        self.tick_buffers: Dict[str, List[MarketTick]] = {}
        self.callbacks: Dict[str, List[Callable]] = {}
        
        # Threading and synchronization
        self.running = False
        self.data_lock = Lock()
        self.feed_thread: Optional[Thread] = None
        
        # Configuration
        self.buffer_size = 1000  # Max bars to keep in memory
        self.update_interval = 1.0  # Seconds between updates
        
    def subscribe(self, symbol: str, timeframe: str = '1m', 
                  callback: Optional[Callable] = None) -> bool:
        """
        Subscribe to market data for a symbol
        
        Args:
            symbol: Trading symbol to subscribe to
            timeframe: Data timeframe (1m, 5m, 15m, 1h, 1d)
            callback: Optional callback function for new data
            
        Returns:
            True if subscription successful
        """
        with self.data_lock:
            if symbol not in self.subscriptions:
                self.subscriptions[symbol] = {
                    'timeframe': timeframe,
                    'active': True,
                    'last_update': None
                }
                self.data_buffers[symbol] = []
                self.tick_buffers[symbol] = []
                self.callbacks[symbol] = []
                
            if callback:
                self.callbacks[symbol].append(callback)
                
        print(f"✅ Subscribed to {symbol} ({timeframe})")
        return True
    
    def unsubscribe(self, symbol: str) -> bool:
        """Unsubscribe from market data for a symbol"""
        with self.data_lock:
            if symbol in self.subscriptions:
                self.subscriptions[symbol]['active'] = False
                del self.subscriptions[symbol]
                del self.data_buffers[symbol]
                del self.tick_buffers[symbol] 
                del self.callbacks[symbol]
                
        print(f"❌ Unsubscribed from {symbol}")
        return True
    
    def start(self) -> bool:
        """Start the market data feed"""
        if self.running:
            print("⚠️  Market data feed already running")
            return False
            
        self.running = True
        self.feed_thread = Thread(target=self._feed_loop, daemon=True)
        self.feed_thread.start()
        
        print("🚀 Market data feed started")
        return True
    
    def stop(self) -> None:
        """Stop the market data feed"""
        self.running = False
        if self.feed_thread:
            self.feed_thread.join(timeout=5)
            
        print("⏹️  Market data feed stopped")
    
    def _feed_loop(self) -> None:
        """Main data feed loop"""
        while self.running:
            try:
                # Update data for all active subscriptions
                with self.data_lock:
                    symbols_to_update = [
                        symbol for symbol, config in self.subscriptions.items()
                        if config['active']
                    ]
                
                for symbol in symbols_to_update:
                    self._update_symbol_data(symbol)
                
                # Sleep until next update
                time.sleep(self.update_interval)
                
            except Exception as e:
                print(f"❌ Error in data feed: {e}")
                time.sleep(5)  # Wait before retrying
    
    def _update_symbol_data(self, symbol: str) -> None:
        """Update data for a specific symbol"""
        try:
            config = self.subscriptions[symbol]
            timeframe = config['timeframe']
            
            print(f"🔄 Updating data for {symbol} ({timeframe})")
            
            # Calculate time range for data fetch
            end_time = datetime.now()
            start_time = end_time - timedelta(hours=24)  # Last 24 hours
            
            # Fetch latest data from API
            new_bars = self._fetch_market_data(
                symbol=symbol,
                start_date=start_time.strftime('%Y-%m-%d'),
                end_date=end_time.strftime('%Y-%m-%d'),
                timeframe=timeframe
            )
            
            print(f"📊 Fetched {len(new_bars)} bars for {symbol}")
            
            if new_bars:
                # Update buffer
                self._update_buffer(symbol, new_bars)
                
                # Trigger callbacks for new data
                self._trigger_callbacks(symbol, new_bars[-1])
                
                # Update last update time
                self.subscriptions[symbol]['last_update'] = datetime.now()
                
                print(f"✅ Updated {symbol} - Latest price: ${new_bars[-1].close:.2f}")
            else:
                print(f"⚠️  No new data for {symbol}")
                
        except Exception as e:
            print(f"❌ Error updating {symbol}: {e}")
            import traceback
            traceback.print_exc()
    
    def _fetch_market_data(self, symbol: str, start_date: str, 
                          end_date: str, timeframe: str) -> List[MarketBar]:
        """Fetch market data from API"""
        try:
            # Map timeframe to API format
            timeframe_map = {
                '1m': 'Minute',
                '5m': 'Minute5',
                '15m': 'Minute15',
                '1h': 'Hour',
                '1d': 'Day'
            }
            
            api_timeframe = timeframe_map.get(timeframe, 'Minute')
            
            print(f"🌐 API request: {symbol} from {start_date} to {end_date} ({api_timeframe})")
            
            # Make API request
            response = self.api.make_authenticated_request(
                'GET',
                '/api/MarketData/bars',
                params={
                    'contract': symbol,
                    'startDate': start_date,
                    'endDate': end_date,
                    'unit': api_timeframe,
                    'limit': 500
                }
            )
            
            print(f"📡 API response status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"📈 API data keys: {list(data.keys()) if isinstance(data, dict) else 'Not a dict'}")
                
                if data.get('success') and data.get('bars'):
                    bars = self._parse_api_response(symbol, data['bars'])
                    print(f"✅ Parsed {len(bars)} bars from API")
                    return bars
                else:
                    print(f"⚠️  API returned no bars: success={data.get('success')}, bars={bool(data.get('bars'))}")
            else:
                print(f"❌ API request failed: {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"Error details: {error_data}")
                except:
                    print(f"Response text: {response.text}")
            
        except Exception as e:
            print(f"❌ API request failed for {symbol}: {e}")
            import traceback
            traceback.print_exc()
            
        return []
    
    def _parse_api_response(self, symbol: str, bars_data: List[Dict]) -> List[MarketBar]:
        """Parse API response into MarketBar objects"""
        market_bars = []
        
        for bar in bars_data:
            try:
                # Parse timestamp
                timestamp_str = bar.get('timestamp') or bar.get('time')
                if timestamp_str:
                    timestamp = pd.to_datetime(timestamp_str)
                else:
                    continue
                
                # Create MarketBar object
                market_bar = MarketBar(
                    symbol=symbol,
                    timestamp=timestamp,
                    open=float(bar.get('open', 0)),
                    high=float(bar.get('high', 0)),
                    low=float(bar.get('low', 0)),
                    close=float(bar.get('close', 0)),
                    volume=int(bar.get('volume', 0))
                )
                
                market_bars.append(market_bar)
                
            except Exception as e:
                print(f"⚠️  Error parsing bar data: {e}")
                continue
        
        return market_bars
    
    def _update_buffer(self, symbol: str, new_bars: List[MarketBar]) -> None:
        """Update data buffer with new bars"""
        if symbol not in self.data_buffers:
            self.data_buffers[symbol] = []
        
        # Add new bars
        self.data_buffers[symbol].extend(new_bars)
        
        # Maintain buffer size limit
        if len(self.data_buffers[symbol]) > self.buffer_size:
            self.data_buffers[symbol] = self.data_buffers[symbol][-self.buffer_size:]
    
    def _trigger_callbacks(self, symbol: str, new_bar: MarketBar) -> None:
        """Trigger registered callbacks for new data"""
        if symbol in self.callbacks:
            for callback in self.callbacks[symbol]:
                try:
                    callback(symbol, new_bar)
                except Exception as e:
                    print(f"⚠️  Error in callback for {symbol}: {e}")
    
    def get_latest_bars(self, symbol: str, count: int = 100) -> pd.DataFrame:
        """
        Get latest bars for a symbol
        
        Args:
            symbol: Trading symbol
            count: Number of latest bars to return
            
        Returns:
            DataFrame with OHLCV data
        """
        with self.data_lock:
            if symbol not in self.data_buffers:
                return pd.DataFrame()
            
            bars = self.data_buffers[symbol][-count:]
            
            if not bars:
                return pd.DataFrame()
            
            # Convert to DataFrame
            data = []
            for bar in bars:
                data.append({
                    'timestamp': bar.timestamp,
                    'open': bar.open,
                    'high': bar.high,
                    'low': bar.low,
                    'close': bar.close,
                    'volume': bar.volume
                })
            
            df = pd.DataFrame(data)
            df.set_index('timestamp', inplace=True)
            return df
    
    def get_current_price(self, symbol: str) -> Optional[float]:
        """Get current price for a symbol"""
        with self.data_lock:
            if symbol in self.data_buffers and self.data_buffers[symbol]:
                return self.data_buffers[symbol][-1].close
        return None
    
    def get_market_status(self, symbol: str) -> Dict[str, Any]:
        """Get market status for a symbol"""
        with self.data_lock:
            if symbol not in self.subscriptions:
                return {'status': 'not_subscribed'}
            
            config = self.subscriptions[symbol]
            last_update = config.get('last_update')
            
            # Check if data is stale
            is_stale = False
            if last_update:
                time_diff = datetime.now() - last_update
                is_stale = time_diff > timedelta(minutes=5)
            
            return {
                'status': 'active' if config['active'] else 'inactive',
                'timeframe': config['timeframe'],
                'last_update': last_update,
                'is_stale': is_stale,
                'buffer_size': len(self.data_buffers.get(symbol, [])),
                'current_price': self.get_current_price(symbol)
            }
    
    def add_simulated_data(self, symbol: str, bars: pd.DataFrame) -> None:
        """
        Add simulated data for testing (when live data unavailable)
        
        Args:
            symbol: Trading symbol
            bars: DataFrame with OHLCV data
        """
        with self.data_lock:
            if symbol not in self.data_buffers:
                self.data_buffers[symbol] = []
            
            # Convert DataFrame to MarketBar objects
            for timestamp, bar in bars.iterrows():
                market_bar = MarketBar(
                    symbol=symbol,
                    timestamp=timestamp,
                    open=bar['open'],
                    high=bar['high'],
                    low=bar['low'],
                    close=bar['close'],
                    volume=bar.get('volume', 0)
                )
                self.data_buffers[symbol].append(market_bar)
            
            # Maintain buffer size
            if len(self.data_buffers[symbol]) > self.buffer_size:
                self.data_buffers[symbol] = self.data_buffers[symbol][-self.buffer_size:]
        
        print(f"📊 Added {len(bars)} simulated bars for {symbol}")


class SimulatedMarketFeed(MarketDataFeed):
    """
    Simulated market data feed for testing
    
    Replays historical data as if it were real-time.
    Useful for testing automation without live market data.
    """
    
    def __init__(self, api_client: TopstepAPI):
        super().__init__(api_client)
        self.simulation_data: Dict[str, pd.DataFrame] = {}
        self.simulation_index: Dict[str, int] = {}
        self.simulation_speed = 1.0  # Speed multiplier
    
    def load_simulation_data(self, symbol: str, data: pd.DataFrame) -> None:
        """Load historical data for simulation"""
        self.simulation_data[symbol] = data.copy()
        self.simulation_index[symbol] = 0
        print(f"📚 Loaded {len(data)} bars for {symbol} simulation")
    
    def set_simulation_speed(self, speed: float) -> None:
        """Set simulation speed multiplier"""
        self.simulation_speed = max(0.1, min(100.0, speed))
        print(f"⚡ Simulation speed set to {self.simulation_speed}x")
    
    def _update_symbol_data(self, symbol: str) -> None:
        """Update simulated data for symbol"""
        if symbol not in self.simulation_data:
            return
        
        data = self.simulation_data[symbol]
        current_index = self.simulation_index[symbol]
        
        if current_index >= len(data):
            print(f"📈 Simulation completed for {symbol}")
            self.subscriptions[symbol]['active'] = False
            return
        
        # Get next bar
        timestamp = data.index[current_index]
        bar_data = data.iloc[current_index]
        
        # Create MarketBar
        new_bar = MarketBar(
            symbol=symbol,
            timestamp=timestamp,
            open=bar_data['open'],
            high=bar_data['high'],
            low=bar_data['low'],
            close=bar_data['close'],
            volume=bar_data.get('volume', 0)
        )
        
        # Update buffer
        self._update_buffer(symbol, [new_bar])
        
        # Trigger callbacks
        self._trigger_callbacks(symbol, new_bar)
        
        # Update index
        self.simulation_index[symbol] += 1
        
        # Update last update time
        self.subscriptions[symbol]['last_update'] = datetime.now()
