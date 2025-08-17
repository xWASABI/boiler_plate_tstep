"""
Backtesting Engine for Strategy Testing
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
import time

from .data_handler import DataHandler
from .portfolio import Portfolio
from .strategy import Strategy


class BacktestResults:
    """Container for backtesting results"""
    
    def __init__(self):
        self.start_date: Optional[datetime] = None
        self.end_date: Optional[datetime] = None
        self.total_return: float = 0.0
        self.total_return_pct: float = 0.0
        self.max_drawdown: float = 0.0
        self.max_drawdown_pct: float = 0.0
        self.sharpe_ratio: float = 0.0
        self.total_trades: int = 0
        self.winning_trades: int = 0
        self.losing_trades: int = 0
        self.win_rate: float = 0.0
        self.avg_win: float = 0.0
        self.avg_loss: float = 0.0
        self.largest_win: float = 0.0
        self.largest_loss: float = 0.0
        self.profit_factor: float = 0.0
        self.avg_trade: float = 0.0
        self.trades_per_day: float = 0.0
        self.equity_curve: List[Dict] = []
        self.trade_log: List[Dict] = []
        self.daily_returns: List[float] = []
        
    def to_dict(self) -> Dict[str, Any]:
        """Convert results to dictionary"""
        return {
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'total_return': self.total_return,
            'total_return_pct': self.total_return_pct,
            'max_drawdown': self.max_drawdown,
            'max_drawdown_pct': self.max_drawdown_pct,
            'sharpe_ratio': self.sharpe_ratio,
            'total_trades': self.total_trades,
            'winning_trades': self.winning_trades,
            'losing_trades': self.losing_trades,
            'win_rate': self.win_rate,
            'avg_win': self.avg_win,
            'avg_loss': self.avg_loss,
            'largest_win': self.largest_win,
            'largest_loss': self.largest_loss,
            'profit_factor': self.profit_factor,
            'avg_trade': self.avg_trade,
            'trades_per_day': self.trades_per_day
        }


class BacktestEngine:
    """
    Main backtesting engine that orchestrates data, portfolio, and strategy
    """
    
    def __init__(self, initial_capital: float = 100000.0):
        self.initial_capital = initial_capital
        self.data_handler: Optional[DataHandler] = None
        self.portfolio: Optional[Portfolio] = None
        self.strategy: Optional[Strategy] = None
        self.results: Optional[BacktestResults] = None
        
    def set_data_handler(self, data_handler: DataHandler) -> None:
        """Set data handler"""
        self.data_handler = data_handler
        
    def set_portfolio(self, portfolio: Portfolio) -> None:
        """Set portfolio"""
        self.portfolio = portfolio
        
    def set_strategy(self, strategy: Strategy) -> None:
        """Set strategy"""
        self.strategy = strategy
        strategy.set_portfolio(self.portfolio)
        strategy.set_data_handler(self.data_handler)
        
    def run_backtest(self, symbol: str, start_date: str, end_date: str, 
                    timeframe: str = '1m') -> BacktestResults:
        """
        Run backtest for given parameters
        
        Args:
            symbol: Trading symbol
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            timeframe: Data timeframe
            
        Returns:
            BacktestResults object
        """
        
        if not all([self.data_handler, self.portfolio, self.strategy]):
            raise ValueError("Data handler, portfolio, and strategy must be set")
            
        print(f"Starting backtest for {symbol}")
        print(f"Period: {start_date} to {end_date}")
        print(f"Timeframe: {timeframe}")
        print(f"Strategy: {self.strategy.name}")
        print(f"Initial Capital: ${self.initial_capital:,.2f}")
        print("-" * 50)
        
        start_time = time.time()
        
        # Initialize strategy
        self.strategy.initialize()
        
        # Fetch historical data
        print("Fetching historical data...")
        data = self.data_handler.fetch_historical_data(
            symbol=symbol,
            start_date=start_date,
            end_date=end_date,
            timeframe=timeframe
        )
        
        if data is None or len(data) == 0:
            raise ValueError("No data retrieved for backtest period")
            
        print(f"Data points: {len(data)}")
        
        # Store data in data handler for strategy access
        self.data_handler.data[symbol] = data
        if symbol not in self.data_handler.symbols:
            self.data_handler.symbols.append(symbol)
        
        # Initialize results
        self.results = BacktestResults()
        self.results.start_date = pd.to_datetime(start_date)
        self.results.end_date = pd.to_datetime(end_date)
        
        # Track equity curve
        equity_curve = []
        previous_portfolio_value = self.initial_capital
        
        # Run strategy on each bar
        print("Running strategy...")
        bar_count = 0
        
        for timestamp, bar in data.iterrows():
            bar_count += 1
            
            # Progress indicator
            if bar_count % 1000 == 0:
                progress = (bar_count / len(data)) * 100
                print(f"Progress: {progress:.1f}% ({bar_count}/{len(data)})")
            
            # Update data handler current position for strategy access
            self.data_handler.current_index = bar_count - 1
            
            # Call strategy
            self.strategy.on_bar(symbol, bar)
            
            # Record equity curve point
            current_value = self.portfolio.get_total_value()
            equity_point = {
                'timestamp': timestamp,
                'portfolio_value': current_value,
                'cash': self.portfolio.cash,
                'unrealized_pnl': self.portfolio.get_unrealized_pnl()
            }
            
            # Add position information
            position = self.portfolio.get_position(symbol)
            if position:
                equity_point['position_quantity'] = position.quantity
                equity_point['position_avg_price'] = position.avg_price
            else:
                equity_point['position_quantity'] = 0
                equity_point['position_avg_price'] = 0
                
            equity_curve.append(equity_point)
            
        # Calculate final results
        print("Calculating results...")
        self._calculate_results(equity_curve)
        
        elapsed_time = time.time() - start_time
        print(f"Backtest completed in {elapsed_time:.2f} seconds")
        
        return self.results
        
    def _calculate_results(self, equity_curve: List[Dict]) -> None:
        """Calculate backtesting results"""
        
        if not equity_curve:
            return
            
        # Convert to DataFrame for easier analysis
        equity_df = pd.DataFrame(equity_curve)
        
        # Basic performance metrics
        final_value = equity_df['portfolio_value'].iloc[-1]
        self.results.total_return = final_value - self.initial_capital
        self.results.total_return_pct = (final_value / self.initial_capital - 1) * 100
        
        # Drawdown calculation
        portfolio_values = equity_df['portfolio_value']
        running_max = portfolio_values.cummax()
        drawdown = portfolio_values - running_max
        drawdown_pct = (drawdown / running_max) * 100
        
        self.results.max_drawdown = drawdown.min()
        self.results.max_drawdown_pct = drawdown_pct.min()
        
        # Daily returns for Sharpe ratio
        equity_df['date'] = equity_df['timestamp'].dt.date
        daily_equity = equity_df.groupby('date')['portfolio_value'].last()
        daily_returns = daily_equity.pct_change().dropna()
        
        if len(daily_returns) > 1:
            self.results.sharpe_ratio = self._calculate_sharpe_ratio(daily_returns)
            self.results.daily_returns = daily_returns.tolist()
        
        # Trade statistics
        self._calculate_trade_statistics()
        
        # Store equity curve
        self.results.equity_curve = equity_curve
        
        # Calculate trading frequency
        if self.results.total_trades > 0:
            trading_days = len(daily_equity)
            self.results.trades_per_day = self.results.total_trades / trading_days if trading_days > 0 else 0
            
    def _calculate_sharpe_ratio(self, daily_returns: pd.Series, risk_free_rate: float = 0.02) -> float:
        """Calculate Sharpe ratio"""
        if len(daily_returns) == 0 or daily_returns.std() == 0:
            return 0.0
            
        # Annualized return
        annualized_return = (1 + daily_returns.mean()) ** 252 - 1
        
        # Annualized volatility
        annualized_vol = daily_returns.std() * np.sqrt(252)
        
        # Sharpe ratio
        return (annualized_return - risk_free_rate) / annualized_vol
        
    def _calculate_trade_statistics(self) -> None:
        """Calculate trade-related statistics"""
        
        if not self.portfolio:
            return
            
        # Get completed trades
        trades = self.portfolio.get_trade_history()
        
        if not trades:
            return
            
        self.results.total_trades = len(trades)
        self.results.trade_log = trades
        
        # Calculate P&L for each trade
        trade_pnls = []
        for trade in trades:
            if 'realized_pnl' in trade:
                trade_pnls.append(trade['realized_pnl'])
        
        if not trade_pnls:
            return
            
        # Win/Loss statistics
        winning_trades = [pnl for pnl in trade_pnls if pnl > 0]
        losing_trades = [pnl for pnl in trade_pnls if pnl < 0]
        
        self.results.winning_trades = len(winning_trades)
        self.results.losing_trades = len(losing_trades)
        self.results.win_rate = (self.results.winning_trades / self.results.total_trades) * 100
        
        # Average win/loss
        self.results.avg_win = np.mean(winning_trades) if winning_trades else 0
        self.results.avg_loss = np.mean(losing_trades) if losing_trades else 0
        
        # Largest win/loss
        self.results.largest_win = max(winning_trades) if winning_trades else 0
        self.results.largest_loss = min(losing_trades) if losing_trades else 0
        
        # Profit factor
        gross_profit = sum(winning_trades) if winning_trades else 0
        gross_loss = abs(sum(losing_trades)) if losing_trades else 0
        self.results.profit_factor = gross_profit / gross_loss if gross_loss > 0 else 0
        
        # Average trade
        self.results.avg_trade = np.mean(trade_pnls)
        
    def print_results(self) -> None:
        """Print formatted results"""
        
        if not self.results:
            print("No results available")
            return
            
        print("\n" + "=" * 60)
        print("BACKTEST RESULTS")
        print("=" * 60)
        
        print(f"Strategy: {self.strategy.name}")
        print(f"Period: {self.results.start_date.strftime('%Y-%m-%d')} to {self.results.end_date.strftime('%Y-%m-%d')}")
        print(f"Initial Capital: ${self.initial_capital:,.2f}")
        
        print("\nPERFORMANCE METRICS:")
        print(f"Final Portfolio Value: ${self.initial_capital + self.results.total_return:,.2f}")
        print(f"Total Return: ${self.results.total_return:,.2f} ({self.results.total_return_pct:.2f}%)")
        print(f"Max Drawdown: ${self.results.max_drawdown:,.2f} ({self.results.max_drawdown_pct:.2f}%)")
        print(f"Sharpe Ratio: {self.results.sharpe_ratio:.3f}")
        
        print("\nTRADE STATISTICS:")
        print(f"Total Trades: {self.results.total_trades}")
        print(f"Winning Trades: {self.results.winning_trades}")
        print(f"Losing Trades: {self.results.losing_trades}")
        print(f"Win Rate: {self.results.win_rate:.1f}%")
        
        if self.results.avg_win != 0:
            print(f"Average Win: ${self.results.avg_win:.2f}")
        if self.results.avg_loss != 0:
            print(f"Average Loss: ${self.results.avg_loss:.2f}")
        if self.results.largest_win != 0:
            print(f"Largest Win: ${self.results.largest_win:.2f}")
        if self.results.largest_loss != 0:
            print(f"Largest Loss: ${self.results.largest_loss:.2f}")
        if self.results.profit_factor != 0:
            print(f"Profit Factor: {self.results.profit_factor:.2f}")
        if self.results.avg_trade != 0:
            print(f"Average Trade: ${self.results.avg_trade:.2f}")
        if self.results.trades_per_day != 0:
            print(f"Trades per Day: {self.results.trades_per_day:.2f}")
            
        print("=" * 60)
        
    def save_results(self, filename: str) -> None:
        """Save results to file"""
        
        if not self.results:
            print("No results to save")
            return
            
        # Convert to dictionary
        results_dict = self.results.to_dict()
        
        # Add equity curve and trade log
        results_dict['equity_curve'] = self.results.equity_curve
        results_dict['trade_log'] = self.results.trade_log
        results_dict['daily_returns'] = self.results.daily_returns
        
        # Save as JSON
        import json
        with open(filename, 'w') as f:
            json.dump(results_dict, f, indent=2, default=str)
            
        print(f"Results saved to {filename}")
        
    def plot_equity_curve(self) -> None:
        """Plot equity curve (requires matplotlib)"""
        
        if not self.results or not self.results.equity_curve:
            print("No equity curve data available")
            return
            
        try:
            import matplotlib.pyplot as plt
            
            # Extract data
            timestamps = [point['timestamp'] for point in self.results.equity_curve]
            values = [point['portfolio_value'] for point in self.results.equity_curve]
            
            # Create plot
            plt.figure(figsize=(12, 6))
            plt.plot(timestamps, values, linewidth=1.5, label='Portfolio Value')
            plt.axhline(y=self.initial_capital, color='r', linestyle='--', alpha=0.7, label='Initial Capital')
            
            plt.title(f'{self.strategy.name} - Equity Curve')
            plt.xlabel('Date')
            plt.ylabel('Portfolio Value ($)')
            plt.legend()
            plt.grid(True, alpha=0.3)
            plt.xticks(rotation=45)
            plt.tight_layout()
            
            # Add performance text
            final_value = values[-1]
            return_pct = ((final_value / self.initial_capital) - 1) * 100
            plt.text(0.02, 0.98, f'Return: {return_pct:.1f}%\nMax DD: {self.results.max_drawdown_pct:.1f}%\nSharpe: {self.results.sharpe_ratio:.2f}',
                    transform=plt.gca().transAxes, verticalalignment='top',
                    bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
            
            plt.show()
            
        except ImportError:
            print("matplotlib not available for plotting")
            print("Install with: pip install matplotlib")


def run_strategy_comparison(strategies: List[Strategy], symbol: str, start_date: str, 
                          end_date: str, timeframe: str = '1m', 
                          initial_capital: float = 100000.0) -> Dict[str, BacktestResults]:
    """
    Run multiple strategies and compare results
    
    Args:
        strategies: List of strategies to test
        symbol: Trading symbol
        start_date: Start date
        end_date: End date
        timeframe: Data timeframe
        initial_capital: Starting capital
        
    Returns:
        Dictionary of results by strategy name
    """
    
    from ..api_client import TopstepAPI
    
    results = {}
    
    for strategy in strategies:
        print(f"\nRunning strategy: {strategy.name}")
        print("-" * 40)
        
        # Create fresh instances for each strategy
        api_client = TopstepAPI()
        data_handler = DataHandler(api_client)
        portfolio = Portfolio(initial_capital)
        
        # Create and run backtest
        engine = BacktestEngine(initial_capital)
        engine.set_data_handler(data_handler)
        engine.set_portfolio(portfolio)
        engine.set_strategy(strategy)
        
        try:
            result = engine.run_backtest(symbol, start_date, end_date, timeframe)
            results[strategy.name] = result
            engine.print_results()
            
        except Exception as e:
            print(f"Error running {strategy.name}: {e}")
            continue
    
    # Print comparison summary
    print("\n" + "=" * 80)
    print("STRATEGY COMPARISON SUMMARY")
    print("=" * 80)
    
    if results:
        print(f"{'Strategy':<25} {'Return %':<12} {'Max DD %':<12} {'Sharpe':<10} {'Trades':<8} {'Win %':<8}")
        print("-" * 80)
        
        for name, result in results.items():
            print(f"{name:<25} {result.total_return_pct:<12.1f} {result.max_drawdown_pct:<12.1f} "
                  f"{result.sharpe_ratio:<10.2f} {result.total_trades:<8} {result.win_rate:<8.1f}")
    
    return results
