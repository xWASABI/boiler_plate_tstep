"""
Data Handler for Backtesting
Manages historical market data and provides data feeds for strategies
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Union
from ..api_client import TopstepAPI


class DataHandler:
    """
    Handles historical market data for backtesting
    Provides data feeds and market data management
    """
    
    def __init__(self, api_client: TopstepAPI):
        self.api = api_client
        self.data: Dict[str, pd.DataFrame] = {}
        self.current_index = 0
        self.symbols = []
        
    def fetch_historical_data(self, symbol: str, start_date: str, end_date: str, 
                            timeframe: str = "5min") -> pd.DataFrame:
        """
        Fetch historical data from Topstep API
        
        Args:
            symbol: Trading symbol (e.g., "CON.F.US.MNQ.U25")
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            timeframe: Data timeframe (5min, 15min, 1H, 1D)
            
        Returns:
            DataFrame with OHLCV data
        """
        # Map timeframe to API parameters
        timeframe_map = {
            "1m": (2, 1),
            "1min": (2, 1),
            "5m": (2, 5),
            "5min": (2, 5),
            "15m": (2, 15),
            "15min": (2, 15),
            "30m": (2, 30),
            "30min": (2, 30),
            "1h": (3, 1),
            "1H": (3, 1),
            "4h": (3, 4),
            "4H": (3, 4),
            "1d": (4, 1),
            "1D": (4, 1)
        }
        
        if timeframe not in timeframe_map:
            raise ValueError(f"Unsupported timeframe: {timeframe}")
            
        unit, unit_number = timeframe_map[timeframe]
        
        # Convert dates to UTC timestamps
        start_dt = datetime.strptime(start_date, '%Y-%m-%d')
        end_dt = datetime.strptime(end_date, '%Y-%m-%d') + timedelta(days=1)
        
        start_time = start_dt.strftime('%Y-%m-%dT%H:%M:%SZ')
        end_time = end_dt.strftime('%Y-%m-%dT%H:%M:%SZ')
        
        payload = {
            "contractId": symbol,
            "live": False,
            "startTime": start_time,
            "endTime": end_time,
            "unit": unit,
            "unitNumber": unit_number,
            "limit": 10000,  # Max data points
            "includePartialBar": False
        }
        
        try:
            response = self.api.make_authenticated_request(
                'POST', '/api/History/retrieveBars', json=payload
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success') and 'bars' in data:
                    bars = data['bars']
                    
                    # Convert to DataFrame
                    df = pd.DataFrame(bars)
                    
                    # Map API field names to standard names
                    field_mapping = {
                        't': 'timestamp',
                        'o': 'open', 
                        'h': 'high',
                        'l': 'low',
                        'c': 'close',
                        'v': 'volume'
                    }
                    
                    # Rename columns to standard names
                    df = df.rename(columns=field_mapping)
                    
                    # Ensure required columns exist
                    required_cols = ['timestamp', 'open', 'high', 'low', 'close', 'volume']
                    for col in required_cols:
                        if col not in df.columns:
                            if col == 'volume':
                                df[col] = 0  # Default volume if not provided
                            else:
                                raise ValueError(f"Missing required column: {col}")
                    
                    # Convert timestamp to datetime
                    if 'timestamp' in df.columns:
                        df['timestamp'] = pd.to_datetime(df['timestamp'])
                        df.set_index('timestamp', inplace=True)
                    
                    # Sort by timestamp
                    df.sort_index(inplace=True)
                    
                    return df
                else:
                    error_msg = data.get('errorMessage', 'Unknown error')
                    raise Exception(f"API error: {error_msg}")
            else:
                raise Exception(f"HTTP error: {response.status_code}")
                
        except Exception as e:
            raise Exception(f"Failed to fetch data for {symbol}: {str(e)}")
    
    def load_data(self, symbol: str, start_date: str, end_date: str, 
                  timeframe: str = "5min") -> None:
        """
        Load and store historical data for a symbol
        
        Args:
            symbol: Trading symbol
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            timeframe: Data timeframe
        """
        print(f"Loading data for {symbol} from {start_date} to {end_date}...")
        
        df = self.fetch_historical_data(symbol, start_date, end_date, timeframe)
        
        if not df.empty:
            self.data[symbol] = df
            if symbol not in self.symbols:
                self.symbols.append(symbol)
            print(f"Loaded {len(df)} bars for {symbol}")
        else:
            print(f"No data loaded for {symbol}")
    
    def get_latest_bars(self, symbol: str, n: int = 1) -> pd.DataFrame:
        """
        Get the latest N bars for a symbol up to current backtest position
        
        Args:
            symbol: Trading symbol
            n: Number of latest bars to return
            
        Returns:
            DataFrame with latest N bars
        """
        if symbol not in self.data:
            return pd.DataFrame()
            
        data = self.data[symbol]
        end_idx = self.current_index + 1
        start_idx = max(0, end_idx - n)
        
        return data.iloc[start_idx:end_idx].copy()
    
    def get_current_bar(self, symbol: str) -> Optional[pd.Series]:
        """
        Get current bar for a symbol at current backtest position
        
        Args:
            symbol: Trading symbol
            
        Returns:
            Current bar as pandas Series or None
        """
        if symbol not in self.data:
            return None
            
        data = self.data[symbol]
        if self.current_index >= len(data):
            return None
            
        return data.iloc[self.current_index].copy()
    
    def advance_time(self) -> bool:
        """
        Advance to next time step in backtest
        
        Returns:
            True if advanced successfully, False if at end of data
        """
        if not self.symbols:
            return False
            
        # Get the maximum length across all symbols
        max_length = max(len(self.data[symbol]) for symbol in self.symbols)
        
        if self.current_index < max_length - 1:
            self.current_index += 1
            return True
        else:
            return False
    
    def get_current_time(self) -> Optional[datetime]:
        """
        Get current timestamp in backtest
        
        Returns:
            Current datetime or None
        """
        if not self.symbols:
            return None
            
        # Use first symbol to get timestamp
        symbol = self.symbols[0]
        if symbol not in self.data:
            return None
            
        data = self.data[symbol]
        if self.current_index >= len(data):
            return None
            
        return data.index[self.current_index]
    
    def reset(self) -> None:
        """Reset backtest to beginning"""
        self.current_index = 0
    
    def is_market_hours(self, current_time: datetime) -> bool:
        """
        Check if current time is within market hours
        
        Args:
            current_time: Current datetime
            
        Returns:
            True if within market hours
        """
        # Standard US market hours (9:30 AM - 4:00 PM ET)
        market_open = current_time.replace(hour=9, minute=30, second=0, microsecond=0)
        market_close = current_time.replace(hour=16, minute=0, second=0, microsecond=0)
        
        return market_open <= current_time <= market_close
    
    def get_total_bars(self, symbol: str) -> int:
        """
        Get total number of bars for a symbol
        
        Args:
            symbol: Trading symbol
            
        Returns:
            Total number of bars
        """
        if symbol not in self.data:
            return 0
        return len(self.data[symbol])
    
    def get_data_summary(self) -> Dict[str, Dict]:
        """
        Get summary information about loaded data
        
        Returns:
            Dictionary with data summary for each symbol
        """
        summary = {}
        
        for symbol in self.symbols:
            if symbol in self.data:
                data = self.data[symbol]
                summary[symbol] = {
                    'total_bars': len(data),
                    'start_date': data.index[0] if not data.empty else None,
                    'end_date': data.index[-1] if not data.empty else None,
                    'columns': list(data.columns)
                }
        
        return summary
