# ORB (Opening Range Breakout) Strategy Guide

## Overview

The ORB (Opening Range Breakout) strategy is a popular day trading strategy that identifies the high and low range established during the first N minutes of the trading session and enters trades when price breaks out of this range.

## Strategy Logic

1. **Opening Range Establishment**: During the first N minutes (default 15), track the highest high and lowest low to establish the opening range.

2. **Breakout Detection**: After the opening range period ends, monitor for:
   - **Long Entry**: Price breaks above the opening range high + confirmation points
   - **Short Entry**: Price breaks below the opening range low - confirmation points

3. **Risk Management**:
   - Position size calculated based on account risk percentage
   - Stop loss placed beyond the opposite side of the range
   - Take profit set using ATR-based multipliers
   - Optional trailing stop feature

4. **Trade Management**:
   - Maximum trades per day limit
   - All positions closed before market close
   - Range size filters to avoid trading on choppy days

## Key Parameters

### Core Settings
- `--orb-minutes`: Opening range period (5-60 minutes, default: 15)
- `--risk-per-trade`: Risk percentage per trade (0.005-0.05, default: 0.01)
- `--stop-atr-mult`: Stop loss ATR multiplier (0.5-3.0, default: 1.5)
- `--target-atr-mult`: Take profit ATR multiplier (1.0-5.0, default: 3.0)

### Range Filters
- `--min-range-size`: Minimum range size in points (default: 0.5)
- `--max-range-size`: Maximum range size in points (default: 10.0)
- `--breakout-confirmation`: Additional points for entry confirmation (default: 0.10)

### Trade Management
- `--max-trades-per-day`: Maximum trades per day (1-5, default: 2)
- `--enable-trailing-stop`: Enable trailing stop feature
- `--trailing-stop-atr`: Trailing stop ATR multiplier (default: 1.0)

### Optional Filters
- `--volume-filter`: Enable volume-based entry filtering
- `--min-volume-ratio`: Minimum volume ratio vs recent average (default: 1.2)

## Usage Examples

### Basic ORB Strategy
```bash
./topstep-cli backtest run --strategy orb \
  --symbol 'CON.F.US.MNQ.U25' \
  --start-date '2025-08-14' \
  --end-date '2025-08-15'
```

### Customized ORB Strategy
```bash
./topstep-cli backtest orb-strategy \
  --symbol 'CON.F.US.MNQ.U25' \
  --start-date '2025-08-14' \
  --end-date '2025-08-15' \
  --orb-minutes 20 \
  --risk-per-trade 0.015 \
  --stop-atr-mult 1.2 \
  --target-atr-mult 2.5 \
  --max-trades-per-day 3 \
  --enable-trailing-stop \
  --save-results orb_results.json
```

### Parameter Optimization
```bash
./topstep-cli backtest optimize-orb \
  --symbol 'CON.F.US.MNQ.U25' \
  --start-date '2025-08-01' \
  --end-date '2025-08-15' \
  --orb-start 10 \
  --orb-end 30 \
  --orb-step 5 \
  --save-results orb_optimization.json
```

### Strategy Comparison
```bash
./topstep-cli backtest compare \
  --symbol 'CON.F.US.MNQ.U25' \
  --start-date '2025-08-01' \
  --end-date '2025-08-15' \
  --save-results strategy_comparison.json
```

## Configuration Recommendations

### Conservative Setup (Lower Risk)
- ORB Minutes: 20-30
- Risk per Trade: 0.5-1.0%
- Stop ATR Multiplier: 1.5-2.0
- Target ATR Multiplier: 3.0-4.0
- Max Trades per Day: 1-2

### Aggressive Setup (Higher Risk/Reward)
- ORB Minutes: 10-15
- Risk per Trade: 1.5-2.0%
- Stop ATR Multiplier: 1.0-1.5
- Target ATR Multiplier: 2.0-2.5
- Max Trades per Day: 2-3

### Scalping Setup (Quick Trades)
- ORB Minutes: 5-10
- Risk per Trade: 0.5-1.0%
- Stop ATR Multiplier: 0.5-1.0
- Target ATR Multiplier: 1.0-1.5
- Max Trades per Day: 3-5
- Enable Trailing Stop

## Best Practices

1. **Market Selection**: Works best on liquid markets with clear opening ranges
2. **Time Frame**: Use 1-minute or 5-minute data for optimal signal detection
3. **Market Conditions**: Most effective in trending market environments
4. **Risk Management**: Never risk more than 1-2% of account per trade
5. **Backtesting**: Always backtest with sufficient historical data
6. **Market Hours**: Ensure you're trading during active market hours

## Common Pitfalls

1. **Range Too Small**: Avoid trading when opening range is too narrow (increases noise)
2. **Range Too Large**: Skip days when opening range is unusually wide (indicates choppy conditions)
3. **Late Entries**: Don't chase breakouts that are too far from the range
4. **Overtrading**: Stick to daily trade limits to avoid revenge trading
5. **News Events**: Be cautious around major economic announcements

## Performance Metrics to Monitor

- **Win Rate**: Should be 40-60% for most ORB strategies
- **Risk/Reward Ratio**: Target at least 1:1.5 risk/reward
- **Maximum Drawdown**: Keep under 10-15% of account
- **Profit Factor**: Aim for 1.2 or higher
- **Average Trade**: Should be positive after accounting for commissions

## Integration with Live Trading

The ORB strategy can be integrated with live trading by:

1. Setting up real-time data feeds
2. Implementing order management system
3. Adding position sizing based on account equity
4. Including commission and slippage costs
5. Monitoring for overnight gaps and news events

## Files Created

- `strategy.py`: Contains the ORBStrategy class implementation
- `cli_commands.py`: Updated with ORB-specific CLI commands
- `demo_orb_backtest.py`: Demo script with mock data
- `demo_orb.sh`: Shell script showing usage examples

## Next Steps

1. Test with real historical data using authenticated API
2. Optimize parameters for specific symbols and timeframes
3. Implement additional filters (volatility, market regime)
4. Add portfolio-level risk management
5. Consider multi-symbol ORB strategies

---

**Note**: This is a demonstration strategy for educational purposes. Always test thoroughly with paper trading before using real money.
