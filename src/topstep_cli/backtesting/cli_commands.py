"""
CLI Commands for Backtesting
"""

import click
from datetime import datetime, timedelta
import json
import os

from ..api_client import TopstepAPI
from .data_handler import DataHandler
from .portfolio import Portfolio
from .strategy import RSIMeanReversionStrategy, BuyAndHoldStrategy, MovingAverageCrossStrategy
from .backtest_engine import BacktestEngine, run_strategy_comparison


def require_auth(f):
    """Decorator to ensure user is authenticated before calling function"""
    def wrapper(*args, **kwargs):
        ctx = click.get_current_context()
        api_client = ctx.obj.get('api_client') if ctx.obj else None
        if not api_client or not api_client.is_authenticated():
            click.echo("❌ Not authenticated. Please login first using 'topstep-cli auth login'")
            return
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    wrapper.__doc__ = f.__doc__
    return wrapper


@click.group(name='backtest')
@click.pass_context
def backtest_group(ctx):
    """Backtesting commands"""
    pass


@backtest_group.command()
@click.option('--symbol', '-s', required=True, help='Trading symbol (e.g., MES)')
@click.option('--start-date', '-sd', required=True, help='Start date (YYYY-MM-DD)')
@click.option('--end-date', '-ed', required=True, help='End date (YYYY-MM-DD)')
@click.option('--timeframe', '-tf', default='1m', help='Timeframe (1m, 5m, 15m, 1h, 1d)')
@click.option('--strategy', '-st', default='rsi_mean_reversion', 
              type=click.Choice(['rsi_mean_reversion', 'buy_and_hold', 'ma_cross']),
              help='Strategy to test')
@click.option('--capital', '-c', default=100000.0, type=float, help='Initial capital')
@click.option('--save-results', '-o', help='Save results to file')
@click.option('--plot', is_flag=True, help='Plot equity curve')
@require_auth
@click.pass_context
def run(ctx, symbol, start_date, end_date, timeframe, strategy, capital, save_results, plot):
    """Run a backtest"""
    
    api_client = ctx.obj['api_client']
    
    try:
        # Create strategy
        if strategy == 'rsi_mean_reversion':
            strategy_obj = RSIMeanReversionStrategy()
        elif strategy == 'buy_and_hold':
            strategy_obj = BuyAndHoldStrategy()
        elif strategy == 'ma_cross':
            strategy_obj = MovingAverageCrossStrategy()
        else:
            click.echo(f"Unknown strategy: {strategy}")
            return
            
        # Create components
        data_handler = DataHandler(api_client)
        portfolio = Portfolio(capital)
        
        # Create and configure engine
        engine = BacktestEngine(capital)
        engine.set_data_handler(data_handler)
        engine.set_portfolio(portfolio)
        engine.set_strategy(strategy_obj)
        
        # Run backtest
        click.echo(f"Running backtest...")
        results = engine.run_backtest(symbol, start_date, end_date, timeframe)
        
        # Print results
        engine.print_results()
        
        # Save results if requested
        if save_results:
            engine.save_results(save_results)
            
        # Plot if requested
        if plot:
            engine.plot_equity_curve()
            
    except Exception as e:
        click.echo(f"Error running backtest: {e}")


@backtest_group.command()
@click.option('--symbol', '-s', required=True, help='Trading symbol (e.g., MES)')
@click.option('--start-date', '-sd', required=True, help='Start date (YYYY-MM-DD)')
@click.option('--end-date', '-ed', required=True, help='End date (YYYY-MM-DD)')
@click.option('--timeframe', '-tf', default='1m', help='Timeframe (1m, 5m, 15m, 1h, 1d)')
@click.option('--capital', '-c', default=100000.0, type=float, help='Initial capital')
@click.option('--save-results', '-o', help='Save comparison results to file')
@require_auth
@click.pass_context
def compare(ctx, symbol, start_date, end_date, timeframe, capital, save_results):
    """Compare multiple strategies"""
    
    api_client = ctx.obj['api_client']
    
    try:
        # Create strategies
        strategies = [
            RSIMeanReversionStrategy(),
            BuyAndHoldStrategy(),
            MovingAverageCrossStrategy()
        ]
        
        # Run comparison
        click.echo("Running strategy comparison...")
        results = run_strategy_comparison(
            strategies=strategies,
            symbol=symbol,
            start_date=start_date,
            end_date=end_date,
            timeframe=timeframe,
            initial_capital=capital
        )
        
        # Save results if requested
        if save_results:
            comparison_data = {}
            for name, result in results.items():
                comparison_data[name] = result.to_dict()
                
            with open(save_results, 'w') as f:
                json.dump(comparison_data, f, indent=2, default=str)
                
            click.echo(f"Comparison results saved to {save_results}")
            
    except Exception as e:
        click.echo(f"Error running comparison: {e}")


@backtest_group.command()
@click.option('--symbol', '-s', required=True, help='Trading symbol (e.g., MES)')
@click.option('--start-date', '-sd', required=True, help='Start date (YYYY-MM-DD)')
@click.option('--end-date', '-ed', required=True, help='End date (YYYY-MM-DD)')
@click.option('--timeframe', '-tf', default='1m', help='Timeframe (1m, 5m, 15m, 1h, 1d)')
@click.option('--capital', '-c', default=100000.0, type=float, help='Initial capital')
@click.option('--rsi-period', default=14, type=int, help='RSI period')
@click.option('--sma-period', default=20, type=int, help='SMA period')
@click.option('--rsi-oversold', default=30, type=int, help='RSI oversold level')
@click.option('--rsi-overbought', default=70, type=int, help='RSI overbought level')
@click.option('--risk-per-trade', default=0.01, type=float, help='Risk per trade (decimal)')
@click.option('--stop-atr-mult', default=1.0, type=float, help='Stop loss ATR multiplier')
@click.option('--target-atr-mult', default=2.0, type=float, help='Target ATR multiplier')
@click.option('--save-results', '-o', help='Save results to file')
@require_auth
@click.pass_context
def rsi_strategy(ctx, symbol, start_date, end_date, timeframe, capital,
                rsi_period, sma_period, rsi_oversold, rsi_overbought,
                risk_per_trade, stop_atr_mult, target_atr_mult, save_results):
    """Run RSI Mean Reversion strategy with custom parameters"""
    
    api_client = ctx.obj['api_client']
    
    try:
        # Create and configure strategy
        strategy = RSIMeanReversionStrategy()
        strategy.set_parameter('rsi_period', rsi_period)
        strategy.set_parameter('sma_period', sma_period)
        strategy.set_parameter('rsi_oversold', rsi_oversold)
        strategy.set_parameter('rsi_overbought', rsi_overbought)
        strategy.set_parameter('risk_per_trade', risk_per_trade)
        strategy.set_parameter('stop_atr_multiplier', stop_atr_mult)
        strategy.set_parameter('target_atr_multiplier', target_atr_mult)
        
        # Create components
        data_handler = DataHandler(api_client)
        portfolio = Portfolio(capital)
        
        # Create and configure engine
        engine = BacktestEngine(capital)
        engine.set_data_handler(data_handler)
        engine.set_portfolio(portfolio)
        engine.set_strategy(strategy)
        
        # Run backtest
        click.echo(f"Running RSI Mean Reversion strategy with custom parameters...")
        click.echo(f"RSI Period: {rsi_period}, SMA Period: {sma_period}")
        click.echo(f"RSI Levels: {rsi_oversold}/{rsi_overbought}")
        click.echo(f"Risk per Trade: {risk_per_trade}")
        click.echo(f"Stop/Target Multipliers: {stop_atr_mult}/{target_atr_mult}")
        
        results = engine.run_backtest(symbol, start_date, end_date, timeframe)
        
        # Print results
        engine.print_results()
        
        # Save results if requested
        if save_results:
            engine.save_results(save_results)
            
    except Exception as e:
        click.echo(f"Error running RSI strategy: {e}")


@backtest_group.command()
@click.option('--symbol', '-s', required=True, help='Trading symbol (e.g., MES)')
@click.option('--start-date', '-sd', required=True, help='Start date (YYYY-MM-DD)')
@click.option('--end-date', '-ed', required=True, help='End date (YYYY-MM-DD)')
@click.option('--timeframe', '-tf', default='1m', help='Timeframe (1m, 5m, 15m, 1h, 1d)')
@click.option('--capital', '-c', default=100000.0, type=float, help='Initial capital')
@click.option('--rsi-start', default=10, type=int, help='RSI period start')
@click.option('--rsi-end', default=20, type=int, help='RSI period end')
@click.option('--rsi-step', default=2, type=int, help='RSI period step')
@click.option('--sma-start', default=15, type=int, help='SMA period start')
@click.option('--sma-end', default=25, type=int, help='SMA period end')
@click.option('--sma-step', default=5, type=int, help='SMA period step')
@click.option('--save-results', '-o', help='Save optimization results to file')
@require_auth
@click.pass_context
def optimize(ctx, symbol, start_date, end_date, timeframe, capital,
            rsi_start, rsi_end, rsi_step, sma_start, sma_end, sma_step, save_results):
    """Optimize RSI Mean Reversion strategy parameters"""
    
    api_client = ctx.obj['api_client']
    
    try:
        click.echo("Running parameter optimization...")
        click.echo(f"RSI periods: {rsi_start} to {rsi_end} by {rsi_step}")
        click.echo(f"SMA periods: {sma_start} to {sma_end} by {sma_step}")
        
        optimization_results = []
        best_return = float('-inf')
        best_params = None
        
        # Generate parameter combinations
        rsi_periods = range(rsi_start, rsi_end + 1, rsi_step)
        sma_periods = range(sma_start, sma_end + 1, sma_step)
        
        total_combinations = len(list(rsi_periods)) * len(list(sma_periods))
        current_combination = 0
        
        for rsi_period in range(rsi_start, rsi_end + 1, rsi_step):
            for sma_period in range(sma_start, sma_end + 1, sma_step):
                current_combination += 1
                
                click.echo(f"Testing combination {current_combination}/{total_combinations}: "
                          f"RSI={rsi_period}, SMA={sma_period}")
                
                try:
                    # Create strategy with parameters
                    strategy = RSIMeanReversionStrategy()
                    strategy.set_parameter('rsi_period', rsi_period)
                    strategy.set_parameter('sma_period', sma_period)
                    
                    # Create fresh components for each test
                    data_handler = DataHandler(api_client)
                    portfolio = Portfolio(capital)
                    
                    # Create and run backtest
                    engine = BacktestEngine(capital)
                    engine.set_data_handler(data_handler)
                    engine.set_portfolio(portfolio)
                    engine.set_strategy(strategy)
                    
                    results = engine.run_backtest(symbol, start_date, end_date, timeframe)
                    
                    # Store results
                    result_data = {
                        'rsi_period': rsi_period,
                        'sma_period': sma_period,
                        'total_return': results.total_return,
                        'total_return_pct': results.total_return_pct,
                        'max_drawdown_pct': results.max_drawdown_pct,
                        'sharpe_ratio': results.sharpe_ratio,
                        'total_trades': results.total_trades,
                        'win_rate': results.win_rate
                    }
                    
                    optimization_results.append(result_data)
                    
                    # Track best result
                    if results.total_return_pct > best_return:
                        best_return = results.total_return_pct
                        best_params = {'rsi_period': rsi_period, 'sma_period': sma_period}
                        
                except Exception as e:
                    click.echo(f"Error with RSI={rsi_period}, SMA={sma_period}: {e}")
                    continue
        
        # Print optimization results
        click.echo("\n" + "=" * 80)
        click.echo("OPTIMIZATION RESULTS")
        click.echo("=" * 80)
        
        if best_params:
            click.echo(f"Best Parameters: RSI={best_params['rsi_period']}, SMA={best_params['sma_period']}")
            click.echo(f"Best Return: {best_return:.2f}%")
            
        # Sort by return
        optimization_results.sort(key=lambda x: x['total_return_pct'], reverse=True)
        
        # Show top 10 results
        click.echo("\nTop 10 Results:")
        click.echo(f"{'RSI':<5} {'SMA':<5} {'Return %':<10} {'Max DD %':<10} {'Sharpe':<8} {'Trades':<8} {'Win %':<8}")
        click.echo("-" * 70)
        
        for result in optimization_results[:10]:
            click.echo(f"{result['rsi_period']:<5} {result['sma_period']:<5} "
                      f"{result['total_return_pct']:<10.1f} {result['max_drawdown_pct']:<10.1f} "
                      f"{result['sharpe_ratio']:<8.2f} {result['total_trades']:<8} {result['win_rate']:<8.1f}")
        
        # Save results if requested
        if save_results:
            with open(save_results, 'w') as f:
                json.dump(optimization_results, f, indent=2)
            click.echo(f"\nOptimization results saved to {save_results}")
            
    except Exception as e:
        click.echo(f"Error running optimization: {e}")


@backtest_group.command()
@click.option('--results-file', '-f', required=True, help='Results file to load')
def show_results(results_file):
    """Show results from a saved backtest"""
    
    try:
        if not os.path.exists(results_file):
            click.echo(f"Results file not found: {results_file}")
            return
            
        with open(results_file, 'r') as f:
            data = json.load(f)
            
        # Check if it's a single result or comparison
        if 'start_date' in data:
            # Single result
            click.echo("=" * 60)
            click.echo("BACKTEST RESULTS")
            click.echo("=" * 60)
            
            if data.get('start_date'):
                click.echo(f"Period: {data['start_date']} to {data['end_date']}")
                
            click.echo(f"Total Return: {data.get('total_return', 0):.2f} ({data.get('total_return_pct', 0):.2f}%)")
            click.echo(f"Max Drawdown: {data.get('max_drawdown_pct', 0):.2f}%")
            click.echo(f"Sharpe Ratio: {data.get('sharpe_ratio', 0):.3f}")
            click.echo(f"Total Trades: {data.get('total_trades', 0)}")
            click.echo(f"Win Rate: {data.get('win_rate', 0):.1f}%")
            
        else:
            # Comparison results
            click.echo("=" * 80)
            click.echo("STRATEGY COMPARISON RESULTS")
            click.echo("=" * 80)
            
            click.echo(f"{'Strategy':<25} {'Return %':<12} {'Max DD %':<12} {'Sharpe':<10} {'Trades':<8} {'Win %':<8}")
            click.echo("-" * 80)
            
            for name, result in data.items():
                click.echo(f"{name:<25} {result.get('total_return_pct', 0):<12.1f} "
                          f"{result.get('max_drawdown_pct', 0):<12.1f} "
                          f"{result.get('sharpe_ratio', 0):<10.2f} "
                          f"{result.get('total_trades', 0):<8} "
                          f"{result.get('win_rate', 0):<8.1f}")
            
    except Exception as e:
        click.echo(f"Error loading results: {e}")


@backtest_group.command() 
@click.option('--symbol', '-s', default='MES', help='Trading symbol')
@click.option('--days', '-d', default=30, type=int, help='Number of days to test')
@click.option('--timeframe', '-tf', default='5m', help='Timeframe')
def quick_test(symbol, days, timeframe):
    """Quick test with sample data"""
    
    try:
        # Calculate dates
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=days)
        
        click.echo(f"Running quick test for {symbol}")
        click.echo(f"Period: {start_date} to {end_date}")
        click.echo(f"Timeframe: {timeframe}")
        click.echo("Note: This uses mock data for testing purposes")
        
        # Create mock data
        import pandas as pd
        import numpy as np
        
        # Generate mock price data
        dates = pd.date_range(start=start_date, end=end_date, freq='5min')
        base_price = 4500.0
        
        # Random walk with trend
        returns = np.random.normal(0.0001, 0.01, len(dates))
        prices = base_price * np.exp(np.cumsum(returns))
        
        # Create OHLC data
        mock_data = pd.DataFrame({
            'open': prices,
            'high': prices * (1 + np.abs(np.random.normal(0, 0.005, len(dates)))),
            'low': prices * (1 - np.abs(np.random.normal(0, 0.005, len(dates)))),
            'close': prices,
            'volume': np.random.randint(100, 1000, len(dates))
        }, index=dates)
        
        # Create mock components
        class MockDataHandler:
            def __init__(self):
                self.data = mock_data
                self.bars = {}
                
            def fetch_historical_data(self, symbol, start_date, end_date, timeframe):
                return self.data
                
            def add_bar(self, symbol, timestamp, bar):
                if symbol not in self.bars:
                    self.bars[symbol] = []
                self.bars[symbol].append((timestamp, bar))
                
            def get_latest_bars(self, symbol, count):
                if symbol not in self.bars:
                    return pd.DataFrame()
                return self.data.iloc[-count:] if len(self.data) >= count else self.data
        
        # Run test
        strategy = RSIMeanReversionStrategy()
        data_handler = MockDataHandler()
        portfolio = Portfolio(100000.0)
        
        engine = BacktestEngine(100000.0)
        engine.set_data_handler(data_handler)
        engine.set_portfolio(portfolio)
        engine.set_strategy(strategy)
        
        # Override run_backtest to use mock data
        engine.strategy.initialize()
        
        equity_curve = []
        for timestamp, bar in mock_data.iterrows():
            data_handler.add_bar(symbol, timestamp, bar)
            strategy.on_bar(symbol, bar)
            
            current_value = portfolio.get_total_value()
            equity_curve.append({
                'timestamp': timestamp,
                'portfolio_value': current_value,
                'cash': portfolio.cash,
                'unrealized_pnl': portfolio.get_unrealized_pnl()
            })
        
        # Calculate and display results
        final_value = portfolio.get_total_value()
        total_return = final_value - 100000.0
        return_pct = (total_return / 100000.0) * 100
        
        print(f"\nQuick Test Results:")
        print(f"Initial Capital: $100,000.00")
        print(f"Final Value: ${final_value:,.2f}")
        print(f"Total Return: ${total_return:,.2f} ({return_pct:.2f}%)")
        print(f"Note: This was a demonstration using mock data")
        
    except Exception as e:
        click.echo(f"Error running quick test: {e}")


# Add backtest commands to main CLI
def add_backtest_commands(cli):
    """Add backtesting commands to main CLI"""
    cli.add_command(backtest_group)
