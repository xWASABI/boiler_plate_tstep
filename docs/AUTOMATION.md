# 🤖 Trade Automation System

Automated trading system that uses backtesting strategies for live trading with real-time market data and order execution.

## 🌟 Features

- **Strategy-Based Trading**: Use proven backtesting strategies for live trading
- **RSI Mean Reversion**: Built-in RSI strategy with customizable parameters
- **Real-Time Data**: Live market data feed integration
- **Risk Management**: Comprehensive risk controls and limits
- **Paper Trading**: Safe testing mode before live trading
- **Order Management**: Professional order execution and tracking
- **Emergency Controls**: Instant stop and position management

## 🚀 Quick Start

### 1. Authentication
```bash
# Login with API key
topstep-cli auth login-key -u YOUR_USERNAME -k YOUR_API_KEY

# Verify authentication
topstep-cli auth status
```

### 2. Start RSI Automation
```bash
# Start with default RSI parameters
topstep-cli automation start --symbol CON.F.US.MNQ.U25 --strategy RSI --paper

# Start with custom parameters
topstep-cli automation start \
  --symbol CON.F.US.MNQ.U25 \
  --strategy RSI \
  --rsi-period 14 \
  --rsi-oversold 30 \
  --rsi-overbought 70 \
  --risk-per-trade 0.01 \
  --max-trades-per-day 3 \
  --paper
```

### 3. Monitor Automation
```bash
# Check status
topstep-cli automation status

# Monitor for 60 minutes
topstep-cli automation monitor --duration 60

# Stop automation
topstep-cli automation stop
```

## 📋 Configuration Files

### Create Sample Configs
```bash
# Create sample configuration files
topstep-cli automation create-configs

# This creates:
# ~/.topstep-cli/automation/rsi_conservative.json
# ~/.topstep-cli/automation/rsi_aggressive.json  
# ~/.topstep-cli/automation/rsi_multi_symbol.json
```

### Use Configuration File
```bash
# Start with configuration file
topstep-cli automation start -c ~/.topstep-cli/automation/rsi_conservative.json

# Validate configuration
topstep-cli automation validate-config my_config.json
```

### Sample Configuration
```json
{
  "strategy_name": "RSI",
  "strategy_params": {
    "rsi_period": 14,
    "rsi_oversold": 30,
    "rsi_overbought": 70,
    "risk_per_trade": 0.01,
    "max_trades_per_day": 3,
    "stop_atr_multiplier": 1.0,
    "target_atr_multiplier": 2.0
  },
  "symbols": ["CON.F.US.MNQ.U25"],
  "timeframe": "1m",
  "paper_trading": true,
  "initial_capital": 100000.0,
  "enable_risk_management": true
}
```

## 🎯 RSI Strategy Details

### Strategy Logic
- **Entry Signals**:
  - LONG: RSI < oversold threshold AND price > SMA
  - SHORT: RSI > overbought threshold AND price < SMA
- **Exit Signals**:
  - Opposite RSI condition
  - Stop loss or take profit hit
  - End of trading day

### Key Parameters
| Parameter | Description | Default |
|-----------|-------------|---------|
| `rsi_period` | RSI calculation period | 14 |
| `rsi_oversold` | Oversold threshold | 30 |
| `rsi_overbought` | Overbought threshold | 70 |
| `sma_period` | SMA filter period | 20 |
| `risk_per_trade` | Risk per trade (% of capital) | 0.01 (1%) |
| `stop_atr_multiplier` | Stop loss distance (ATR units) | 1.0 |
| `target_atr_multiplier` | Take profit distance (ATR units) | 2.0 |
| `max_trades_per_day` | Maximum daily trades | 3 |

### Time Filters
- **Trading Hours**: 9:30 AM - 4:00 PM ET
- **Force Close**: 3:55 PM ET (before market close)
- **Daily Reset**: Trade counter resets each trading day

## 🛡️ Risk Management

### Built-in Controls
- **Position Limits**: Maximum contracts per symbol
- **Daily Loss Limit**: Stop trading if daily loss exceeds limit
- **Drawdown Limit**: Emergency stop on excessive drawdown
- **Trading Hours**: Only trade during market hours
- **Volatility Filter**: Block trades during high volatility

### Risk Limits Configuration
```json
{
  "risk_limits": {
    "max_position_size": 5,
    "daily_loss_limit": 1000.0,
    "max_drawdown_pct": 5.0,
    "max_consecutive_losses": 5,
    "trading_start_time": "09:30",
    "trading_end_time": "16:00",
    "forced_close_time": "15:55"
  }
}
```

## 🧪 Testing

### Test with Simulated Data
```bash
# Run quick test with simulated data
topstep-cli automation test-rsi --symbol CON.F.US.MNQ.U25 --duration 5 --speed 10

# This will:
# - Use historical data for simulation
# - Run at 10x speed
# - Show results after 5 minutes
```

### Paper Trading
```bash
# Always start with paper trading
topstep-cli automation start --paper --symbol CON.F.US.MNQ.U25

# Monitor performance for several days/weeks
# Only switch to live trading after consistent profits
```

## 📊 Monitoring and Analysis

### Real-time Status
```bash
# Quick status check
topstep-cli automation status

# Detailed monitoring
topstep-cli automation monitor --duration 120 --interval 30
```

### Status Information
- Portfolio value and P&L
- Active positions and orders
- Daily trade count
- Risk events and violations
- Strategy performance metrics

## ⚠️ Safety Features

### Emergency Controls
```bash
# Emergency stop (closes all positions)
topstep-cli automation emergency-stop --reason "Market volatility"

# Manual pause (stops new trades)
topstep-cli automation pause

# Resume trading
topstep-cli automation resume
```

### Automatic Safeguards
- **Daily Loss Limit**: Automatic stop if daily loss exceeds limit
- **Drawdown Protection**: Emergency stop on excessive portfolio drawdown
- **Market Hours**: No trading outside designated hours
- **Position Limits**: Prevents over-leveraging
- **Connection Monitoring**: Handles API disconnections

## 🔧 Advanced Usage

### Custom Strategy Development
```python
from src.topstep_cli.automation import TradeAutomation, AutomationConfig
from src.topstep_cli.backtesting.strategy import Strategy

# Create custom strategy class
class MyCustomStrategy(Strategy):
    def on_bar(self, symbol, bar):
        # Implement your trading logic
        pass

# Use with automation
config = AutomationConfig(strategy_name="Custom")
automation = TradeAutomation(api, config)
automation.set_strategy(MyCustomStrategy())
```

### Multiple Symbol Trading
```json
{
  "symbols": [
    "CON.F.US.MNQ.U25",
    "CON.F.US.ES.U25", 
    "CON.F.US.RTY.U25"
  ],
  "strategy_params": {
    "risk_per_trade": 0.005
  }
}
```

## 📈 Performance Optimization

### Parameter Tuning Tips
1. **RSI Period**: 
   - Shorter (10-12): More signals, higher noise
   - Longer (18-21): Fewer signals, smoother
   
2. **Thresholds**:
   - Tighter (25/75): Fewer but stronger signals
   - Wider (35/65): More frequent trades

3. **Risk Management**:
   - Lower risk per trade for consistency
   - Adjust stop/target ratios based on market conditions

### Backtesting Integration
```bash
# First backtest your parameters
topstep-cli backtest run-rsi \
  --symbol CON.F.US.MNQ.U25 \
  --start-date 2024-01-01 \
  --rsi-period 14 \
  --oversold 30 \
  --overbought 70

# Then use same parameters for automation
topstep-cli automation start \
  --symbol CON.F.US.MNQ.U25 \
  --rsi-period 14 \
  --rsi-oversold 30 \
  --rsi-overbought 70
```

## 🚨 Important Warnings

### Before Live Trading
1. **Test Thoroughly**: Use paper trading for at least 2-4 weeks
2. **Understand Risk**: Only risk capital you can afford to lose
3. **Market Conditions**: Strategy performance varies with market conditions
4. **Monitor Actively**: Don't set and forget - monitor regularly
5. **Start Small**: Begin with minimum position sizes

### Known Limitations
- Strategy works best in trending/ranging markets
- May struggle in highly volatile or news-driven conditions
- Requires stable internet connection for real-time data
- API rate limits may affect very high-frequency trading

## 🆘 Troubleshooting

### Common Issues

#### Authentication Failed
```bash
# Re-authenticate
topstep-cli auth login-key -u USERNAME -k API_KEY

# Check credentials
topstep-cli auth status
```

#### No Market Data
```bash
# Check API connection
topstep-cli ping

# Verify symbol format
# Correct: CON.F.US.MNQ.U25
# Incorrect: MNQ, MNQU25
```

#### Strategy Not Trading
- Check trading hours (9:30 AM - 4:00 PM ET)
- Verify RSI conditions are met
- Check daily trade limit
- Review risk management settings

#### High Risk Events
- Lower position sizes
- Increase stop loss levels
- Reduce daily trade limits
- Check volatility filters

### Getting Help
1. Check automation status for error messages
2. Review risk events in logs
3. Verify configuration file format
4. Test with simulated data first

## 📚 Additional Resources

- [Backtesting Documentation](../docs/BACKTESTING.md)
- [API Documentation](../docs/README.md)
- [Risk Management Guide](../docs/RISK_MANAGEMENT.md)
- [Strategy Development Guide](../docs/STRATEGY_DEVELOPMENT.md)

---

**⚠️ DISCLAIMER**: Automated trading involves substantial risk. Past performance does not guarantee future results. Only trade with capital you can afford to lose. Always test thoroughly with paper trading before risking real money.
