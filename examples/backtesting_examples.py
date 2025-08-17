#!/usr/bin/env python3
"""
Backtesting Example Script
Demonstrates how to use the Topstep CLI backtesting framework
"""

import sys
import os
from datetime import datetime, timedelta

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from topstep_cli.api_client import TopstepAPI
from topstep_cli.backtesting.data_handler import DataHandler
from topstep_cli.backtesting.portfolio import Portfolio
from topstep_cli.backtesting.strategy import RSIMeanReversionStrategy, BuyAndHoldStrategy, MovingAverageCrossStrategy
from topstep_cli.backtesting.backtest_engine import BacktestEngine, run_strategy_comparison


def example_single_strategy():
    """Example: Run a single strategy backtest"""
    print("=" * 60)
    print("EXAMPLE 1: Single Strategy Backtest")
    print("=" * 60)
    
    # Note: This example uses mock data for demonstration
    # In real usage, you would login first: api_client.login()
    
    try:
        # Create API client (would need authentication in real usage)
        api_client = TopstepAPI()
        
        # Set up backtest parameters
        symbol = 'MES'
        start_date = '2024-01-01'
        end_date = '2024-01-31'
        timeframe = '5m'
        initial_capital = 100000.0
        
        print(f"Symbol: {symbol}")
        print(f"Period: {start_date} to {end_date}")
        print(f"Timeframe: {timeframe}")
        print(f"Initial Capital: ${initial_capital:,.2f}")
        print(f"Strategy: RSI Mean Reversion")
        print()
        
        # Create components
        data_handler = DataHandler(api_client)
        portfolio = Portfolio(initial_capital)
        strategy = RSIMeanReversionStrategy()
        
        # Configure strategy parameters (optional)
        strategy.set_parameter('rsi_period', 14)
        strategy.set_parameter('sma_period', 20)
        strategy.set_parameter('rsi_oversold', 30)
        strategy.set_parameter('rsi_overbought', 70)
        
        # Create backtest engine
        engine = BacktestEngine(initial_capital)
        engine.set_data_handler(data_handler)
        engine.set_portfolio(portfolio)
        engine.set_strategy(strategy)
        
        # Run backtest (this would fail without real data/auth)
        print("Note: This example would run a real backtest with proper authentication")
        print("For demonstration, showing expected output format:")
        print()
        
        # Mock results display
        print("Starting backtest for MES")
        print("Period: 2024-01-01 to 2024-01-31")
        print("Timeframe: 5m")
        print("Strategy: RSI Mean Reversion")
        print("Initial Capital: $100,000.00")
        print("-" * 50)
        print("Initializing RSI Mean Reversion strategy...")
        print("Parameters: {'rsi_period': 14, 'sma_period': 20, ...}")
        print("Fetching historical data...")
        print("Data points: 8,928")
        print("Running strategy...")
        print("Progress: 25.0% (2,232/8,928)")
        print("Progress: 50.0% (4,464/8,928)")
        print("Progress: 75.0% (6,696/8,928)")
        print("Progress: 100.0% (8,928/8,928)")
        print("Calculating results...")
        print("Backtest completed in 12.34 seconds")
        print()
        
        # Mock results
        print("=" * 60)
        print("BACKTEST RESULTS")
        print("=" * 60)
        print("Strategy: RSI Mean Reversion")
        print("Period: 2024-01-01 to 2024-01-31")
        print("Initial Capital: $100,000.00")
        print()
        print("PERFORMANCE METRICS:")
        print("Final Portfolio Value: $102,450.00")
        print("Total Return: $2,450.00 (2.45%)")
        print("Max Drawdown: -$1,200.00 (-1.20%)")
        print("Sharpe Ratio: 1.245")
        print()
        print("TRADE STATISTICS:")
        print("Total Trades: 28")
        print("Winning Trades: 17")
        print("Losing Trades: 11")
        print("Win Rate: 60.7%")
        print("Average Win: $215.50")
        print("Average Loss: -$145.20")
        print("Largest Win: $450.00")
        print("Largest Loss: -$325.00")
        print("Profit Factor: 1.48")
        print("Average Trade: $87.50")
        print("Trades per Day: 1.27")
        print("=" * 60)
        
    except Exception as e:
        print(f"Error in single strategy example: {e}")
        print("Note: This is expected without proper authentication and data access")


def example_strategy_comparison():
    """Example: Compare multiple strategies"""
    print("\n" + "=" * 60)
    print("EXAMPLE 2: Strategy Comparison")
    print("=" * 60)
    
    print("This example would compare multiple strategies:")
    print("1. RSI Mean Reversion")
    print("2. Buy and Hold")
    print("3. Moving Average Crossover")
    print()
    
    # Mock comparison results
    print("=" * 80)
    print("STRATEGY COMPARISON SUMMARY")
    print("=" * 80)
    print(f"{'Strategy':<25} {'Return %':<12} {'Max DD %':<12} {'Sharpe':<10} {'Trades':<8} {'Win %':<8}")
    print("-" * 80)
    print(f"{'RSI Mean Reversion':<25} {'2.45':<12} {'-1.20':<12} {'1.245':<10} {'28':<8} {'60.7':<8}")
    print(f"{'Buy and Hold':<25} {'1.85':<12} {'-2.15':<12} {'0.892':<10} {'1':<8} {'100.0':<8}")
    print(f"{'Moving Average Cross':<25} {'3.12':<12} {'-1.80':<12} {'1.156':<10} {'15':<8} {'66.7':<8}")
    print()


def example_parameter_optimization():
    """Example: Parameter optimization"""
    print("\n" + "=" * 60)
    print("EXAMPLE 3: Parameter Optimization")
    print("=" * 60)
    
    print("This example would optimize RSI and SMA parameters:")
    print("RSI Period: 10-20 (step 2)")
    print("SMA Period: 15-25 (step 5)")
    print("Total combinations: 6 x 3 = 18")
    print()
    
    # Mock optimization results
    print("Testing combination 1/18: RSI=10, SMA=15")
    print("Testing combination 2/18: RSI=10, SMA=20")
    print("Testing combination 3/18: RSI=10, SMA=25")
    print("...")
    print("Testing combination 18/18: RSI=20, SMA=25")
    print()
    
    print("=" * 80)
    print("OPTIMIZATION RESULTS")
    print("=" * 80)
    print("Best Parameters: RSI=14, SMA=20")
    print("Best Return: 2.45%")
    print()
    print("Top 5 Results:")
    print(f"{'RSI':<5} {'SMA':<5} {'Return %':<10} {'Max DD %':<10} {'Sharpe':<8}")
    print("-" * 50)
    print(f"{'14':<5} {'20':<5} {'2.45':<10} {'-1.20':<10} {'1.245':<8}")
    print(f"{'16':<5} {'20':<5} {'2.38':<10} {'-1.35':<10} {'1.201':<8}")
    print(f"{'12':<5} {'15':<5} {'2.22':<10} {'-1.45':<10} {'1.156':<8}")
    print(f"{'14':<5} {'25':<5} {'2.18':<10} {'-1.28':<10} {'1.134':<8}")
    print(f"{'18':<5} {'20':<5} {'2.05':<10} {'-1.55':<10} {'1.098':<8}")


def example_custom_strategy():
    """Example: Creating a custom strategy"""
    print("\n" + "=" * 60)
    print("EXAMPLE 4: Custom Strategy Development")
    print("=" * 60)
    
    print("Here's how to create a custom strategy:")
    print()
    
    strategy_code = '''
from topstep_cli.backtesting.strategy import Strategy
from topstep_cli.backtesting.indicators import RSI, SMA
from topstep_cli.backtesting.portfolio import OrderSide, OrderType

class MyCustomStrategy(Strategy):
    def __init__(self):
        super().__init__("My Custom Strategy")
        self.parameters = {
            'rsi_period': 14,
            'threshold': 50,
            'position_size': 1
        }
    
    def initialize(self):
        print(f"Initializing {self.name}")
        print(f"RSI Period: {self.get_parameter('rsi_period')}")
    
    def on_bar(self, symbol: str, bar: pd.Series) -> None:
        # Get historical data
        lookback = self.get_parameter('rsi_period') + 5
        hist_bars = self.data_handler.get_latest_bars(symbol, lookback)
        
        if len(hist_bars) < lookback:
            return
            
        # Calculate RSI
        rsi = RSI(hist_bars['close'], self.get_parameter('rsi_period'))
        current_rsi = rsi.iloc[-1]
        
        if current_rsi is None:
            return
            
        # Get current position
        position = self.portfolio.get_position(symbol)
        current_quantity = position.quantity if position else 0
        
        # Trading logic
        if current_rsi > self.get_parameter('threshold') and current_quantity <= 0:
            # Go long
            self.portfolio.place_order(
                symbol=symbol,
                side=OrderSide.BUY,
                quantity=self.get_parameter('position_size'),
                order_type=OrderType.MARKET,
                timestamp=bar.name
            )
            
        elif current_rsi < self.get_parameter('threshold') and current_quantity >= 0:
            # Go short or close long
            if current_quantity > 0:
                # Close long first
                self.portfolio.place_order(
                    symbol=symbol,
                    side=OrderSide.SELL,
                    quantity=current_quantity,
                    order_type=OrderType.MARKET,
                    timestamp=bar.name
                )
        
        # Process orders and update portfolio
        self.portfolio.process_orders(symbol, bar)
        self.portfolio.update_portfolio(symbol, bar['close'], bar.name)
'''
    
    print(strategy_code)


def example_usage_tips():
    """Example: Usage tips and best practices"""
    print("\n" + "=" * 60)
    print("EXAMPLE 5: Usage Tips and Best Practices")
    print("=" * 60)
    
    tips = [
        "1. AUTHENTICATION",
        "   Always login before running backtests:",
        "   topstep-cli auth login",
        "",
        "2. DATA MANAGEMENT",
        "   Start with shorter time periods for testing:",
        "   - Use 1-7 days for initial strategy development",
        "   - Use 1-3 months for parameter optimization",
        "   - Use 6+ months for final validation",
        "",
        "3. STRATEGY DEVELOPMENT",
        "   Follow these steps:",
        "   - Start with simple buy/sell logic",
        "   - Add proper risk management",
        "   - Test on multiple market conditions",
        "   - Validate with out-of-sample data",
        "",
        "4. PARAMETER OPTIMIZATION",
        "   Best practices:",
        "   - Use reasonable parameter ranges",
        "   - Avoid over-optimization (curve fitting)",
        "   - Test optimized parameters on new data",
        "   - Consider transaction costs",
        "",
        "5. PERFORMANCE ANALYSIS",
        "   Focus on these metrics:",
        "   - Risk-adjusted returns (Sharpe ratio)",
        "   - Maximum drawdown",
        "   - Trade frequency and consistency",
        "   - Out-of-sample performance",
        "",
        "6. COMMAND LINE EXAMPLES",
        "   # Basic backtest",
        "   topstep-cli backtest run -s MES -sd 2024-01-01 -ed 2024-01-31",
        "",
        "   # With custom parameters",
        "   topstep-cli backtest rsi-strategy -s MES \\",
        "     --rsi-period 14 --rsi-oversold 30 --risk-per-trade 0.01",
        "",
        "   # Strategy comparison",
        "   topstep-cli backtest compare -s MES -sd 2024-01-01 -ed 2024-01-31",
        "",
        "   # Parameter optimization",
        "   topstep-cli backtest optimize -s MES \\",
        "     --rsi-start 10 --rsi-end 20 --sma-start 15 --sma-end 25",
        "",
        "7. INTERACTIVE INTERFACE",
        "   For easier usage, try the interactive interface:",
        "   topstep-interactive",
        "   Then navigate: Main Menu > Backtesting",
        "",
        "8. SAVING RESULTS",
        "   Always save important results:",
        "   topstep-cli backtest run -s MES ... -o results.json",
        "   topstep-cli backtest show-results -f results.json",
    ]
    
    for tip in tips:
        print(tip)


def main():
    """Run all examples"""
    print("TOPSTEP CLI BACKTESTING FRAMEWORK")
    print("Examples and Usage Demonstrations")
    print("=" * 60)
    
    try:
        example_single_strategy()
        example_strategy_comparison()
        example_parameter_optimization()
        example_custom_strategy()
        example_usage_tips()
        
        print("\n" + "=" * 60)
        print("EXAMPLES COMPLETED")
        print("=" * 60)
        print()
        print("To run real backtests:")
        print("1. Login: topstep-cli auth login")
        print("2. Run: topstep-cli backtest run -s MES -sd 2024-01-01 -ed 2024-01-31")
        print("3. Or use interactive: topstep-interactive")
        print()
        print("For more information, see docs/BACKTESTING.md")
        
    except KeyboardInterrupt:
        print("\n\nExamples interrupted by user")
    except Exception as e:
        print(f"\nError running examples: {e}")


if __name__ == '__main__':
    main()
