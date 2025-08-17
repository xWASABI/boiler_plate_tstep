# Backtesting Framework

## Overview

The Topstep CLI includes a comprehensive backtesting framework that allows you to test trading strategies against historical data from the Topstep API. The framework supports multiple built-in strategies and provides tools for parameter optimization and performance analysis.

## Features

- **Multiple Strategies**: RSI Mean Reversion, Buy & Hold, Moving Average Crossover
- **Technical Indicators**: RSI, SMA, ATR, MACD, Bollinger Bands, Stochastic, Williams %R, CCI, ROC
- **Portfolio Management**: Full order lifecycle, position tracking, P&L calculation
- **Risk Management**: Position sizing, stop losses, profit targets
- **Performance Analytics**: Sharpe ratio, drawdown analysis, win rate, profit factor
- **Parameter Optimization**: Grid search optimization for strategy parameters
- **Data Handling**: Real-time data from Topstep API with multiple timeframes

## Quick Start

### Command Line Interface

```bash
# Run RSI Mean Reversion strategy
topstep-cli backtest run -s MES -sd 2024-01-01 -ed 2024-01-31 -tf 5m

# Compare multiple strategies
topstep-cli backtest compare -s MES -sd 2024-01-01 -ed 2024-01-31

# Run with custom parameters
topstep-cli backtest rsi-strategy -s MES -sd 2024-01-01 -ed 2024-01-31 \
  --rsi-period 14 --sma-period 20 --rsi-oversold 30 --rsi-overbought 70

# Parameter optimization
topstep-cli backtest optimize -s MES -sd 2024-01-01 -ed 2024-01-31 \
  --rsi-start 10 --rsi-end 20 --sma-start 15 --sma-end 25

# Quick test with sample data
topstep-cli backtest quick-test -s MES -d 30

# View saved results
topstep-cli backtest show-results -f backtest_results.json
```

### Interactive Interface

```bash
# Launch interactive CLI
topstep-interactive

# Navigate to: Main Menu > Backtesting
# Choose from various backtesting options
```

## RSI Mean Reversion Strategy

The flagship strategy implements a mean reversion approach using RSI and moving averages:

### Strategy Logic

1. **Entry Conditions**:
   - **Long**: RSI < oversold threshold AND price > SMA
   - **Short**: RSI > overbought threshold AND price < SMA

2. **Exit Conditions**:
   - **Opposite RSI signal**: RSI crosses back to other extreme
   - **Stop Loss**: Price moves against position by ATR multiplier
   - **Profit Target**: Price moves in favor by ATR multiplier
   - **Market Close**: All positions closed before session end

3. **Risk Management**:
   - Position sizing based on account percentage and ATR
   - Maximum trades per day limit
   - Trading hours restrictions
   - Volatility filter using ATR

### Default Parameters

```python
{
    'rsi_period': 14,           # RSI calculation period
    'sma_period': 20,           # SMA calculation period
    'atr_period': 14,           # ATR calculation period
    'rsi_oversold': 30,         # RSI oversold level
    'rsi_overbought': 70,       # RSI overbought level
    'risk_per_trade': 0.01,     # Risk 1% of account per trade
    'atr_volatility_filter': 0.005,  # Minimum volatility
    'stop_atr_multiplier': 1.0, # Stop loss distance
    'target_atr_multiplier': 2.0,    # Profit target distance
    'max_trades_per_day': 3,    # Maximum daily trades
    'core_trading_start': time(9, 30),   # Trading start
    'core_trading_end': time(16, 0),     # Trading end
    'close_time': time(15, 55)  # Position close time
}
```

## Technical Indicators

The framework includes a comprehensive technical analysis library:

### Trend Indicators
- **SMA**: Simple Moving Average
- **EMA**: Exponential Moving Average

### Momentum Indicators
- **RSI**: Relative Strength Index
- **Stochastic**: Stochastic Oscillator
- **Williams %R**: Williams Percent Range
- **ROC**: Rate of Change

### Volatility Indicators
- **ATR**: Average True Range
- **Bollinger Bands**: Price channel based on standard deviation

### Volume-Price Indicators
- **MACD**: Moving Average Convergence Divergence
- **CCI**: Commodity Channel Index

## Portfolio Management

### Order Types
- **Market**: Execute immediately at current price
- **Limit**: Execute at specified price or better
- **Stop**: Execute when price reaches stop level

### Position Tracking
- Quantity and average price tracking
- Unrealized and realized P&L calculation
- Commission and fee handling
- Point value and tick size support

### Trade Lifecycle
1. Order placement and validation
2. Order execution and fill simulation
3. Position opening/modification
4. P&L calculation and tracking
5. Position closing and trade completion

## Performance Analytics

### Return Metrics
- **Total Return**: Absolute dollar return
- **Total Return %**: Percentage return on initial capital
- **Annualized Return**: Return scaled to annual basis

### Risk Metrics
- **Maximum Drawdown**: Largest peak-to-trough decline
- **Maximum Drawdown %**: Drawdown as percentage of peak
- **Sharpe Ratio**: Risk-adjusted return metric
- **Volatility**: Standard deviation of returns

### Trade Statistics
- **Total Trades**: Number of completed trades
- **Win Rate**: Percentage of profitable trades
- **Average Win/Loss**: Average profit/loss per trade
- **Profit Factor**: Gross profit / Gross loss
- **Largest Win/Loss**: Best and worst single trade

## Parameter Optimization

The framework supports grid search optimization for strategy parameters:

### Optimization Process
1. Define parameter ranges (start, end, step)
2. Generate all parameter combinations
3. Run backtest for each combination
4. Rank results by performance metric
5. Return best parameter set

### Example Optimization

```python
# Optimize RSI and SMA periods
results = optimize_strategy(
    strategy=RSIMeanReversionStrategy(),
    symbol='MES',
    start_date='2024-01-01',
    end_date='2024-01-31',
    parameters={
        'rsi_period': range(10, 21, 2),    # 10, 12, 14, 16, 18, 20
        'sma_period': range(15, 26, 5),    # 15, 20, 25
    }
)
```

## Data Management

### Historical Data
- Fetches data from Topstep API
- Supports multiple timeframes: 1m, 5m, 15m, 1h, 1d
- Handles timezone conversion and market hours
- Caches data for efficient backtesting

### Timeframe Mapping
- **1m**: 1-minute bars
- **5m**: 5-minute bars  
- **15m**: 15-minute bars
- **1h**: 1-hour bars
- **1d**: Daily bars

## Creating Custom Strategies

### Strategy Base Class

```python
from topstep_cli.backtesting.strategy import Strategy

class MyCustomStrategy(Strategy):
    def __init__(self):
        super().__init__("My Custom Strategy")
        self.parameters = {
            'param1': 10,
            'param2': 0.5
        }
    
    def initialize(self):
        """Called once at start of backtest"""
        print(f"Initializing {self.name}")
    
    def on_bar(self, symbol: str, bar: pd.Series) -> None:
        """Called for each new price bar"""
        # Get historical data
        hist_bars = self.data_handler.get_latest_bars(symbol, 20)
        
        # Calculate indicators
        # Implement trading logic
        # Place orders using self.portfolio.place_order()
```

### Strategy Components

1. **Initialization**: Set up parameters and state
2. **Bar Processing**: Analyze each price bar
3. **Signal Generation**: Identify entry/exit opportunities
4. **Order Management**: Place and manage orders
5. **Risk Management**: Position sizing and risk controls

## Results Output

### Console Output
- Formatted performance summary
- Trade statistics table
- Progress indicators during execution

### File Output
- JSON format for programmatic access
- Complete equity curve data
- Trade-by-trade details
- Parameter settings and metadata

### Visualization
- Equity curve plotting (requires matplotlib)
- Drawdown charts
- Performance comparison plots

## Best Practices

### Strategy Development
1. Start with simple logic and add complexity gradually
2. Include proper risk management from the beginning
3. Test on multiple time periods and market conditions
4. Validate results with out-of-sample data

### Parameter Optimization
1. Use reasonable parameter ranges
2. Avoid over-optimization (curve fitting)
3. Consider transaction costs and slippage
4. Validate optimized parameters on new data

### Performance Analysis
1. Focus on risk-adjusted returns, not just total return
2. Analyze worst-case scenarios and drawdowns
3. Consider trade frequency and market impact
4. Compare against benchmark strategies

### Data Considerations
1. Ensure sufficient historical data for testing
2. Be aware of survivorship bias in data
3. Consider market regime changes
4. Account for holidays and market closures

## Troubleshooting

### Common Issues

1. **Authentication Errors**
   - Ensure you're logged in: `topstep-cli auth login`
   - Check API credentials and permissions

2. **Data Retrieval Issues**
   - Verify symbol and date format
   - Check market hours and holidays
   - Ensure stable internet connection

3. **Performance Issues**
   - Use appropriate timeframes for data size
   - Limit optimization parameter ranges
   - Consider using smaller date ranges for testing

4. **Memory Issues**
   - Reduce data size or timeframe
   - Clear cache between runs
   - Monitor system resources

### Error Messages

- **"No data retrieved"**: Check symbol, dates, and API access
- **"Strategy failed"**: Review strategy logic and parameters
- **"Insufficient data"**: Increase lookback period or date range
- **"Authentication required"**: Login with valid credentials

## Examples

### Basic Backtest

```python
from topstep_cli.backtesting import *

# Create components
api_client = TopstepAPI()
data_handler = DataHandler(api_client)
portfolio = Portfolio(100000)
strategy = RSIMeanReversionStrategy()

# Run backtest
engine = BacktestEngine(100000)
engine.set_data_handler(data_handler)
engine.set_portfolio(portfolio)
engine.set_strategy(strategy)

results = engine.run_backtest('MES', '2024-01-01', '2024-01-31', '5m')
engine.print_results()
```

### Strategy Comparison

```python
strategies = [
    RSIMeanReversionStrategy(),
    BuyAndHoldStrategy(),
    MovingAverageCrossStrategy()
]

results = run_strategy_comparison(
    strategies=strategies,
    symbol='MES',
    start_date='2024-01-01',
    end_date='2024-01-31',
    timeframe='5m'
)
```

### Parameter Optimization

```python
# Optimize RSI parameters
optimizer = ParameterOptimizer()
best_params = optimizer.optimize(
    strategy=RSIMeanReversionStrategy(),
    symbol='MES',
    start_date='2024-01-01',
    end_date='2024-01-31',
    parameters={
        'rsi_period': range(10, 21),
        'rsi_oversold': range(25, 36),
        'rsi_overbought': range(65, 76)
    }
)
```
