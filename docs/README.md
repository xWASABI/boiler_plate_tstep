# Topstep API CLI Tool

A comprehensive command-line interface for interacting with the Topstep trading API. This tool provides both a traditional command-line interface and an interactive menu-driven interface for easy API access, plus a complete backtesting framework for strategy development.

## Features

- **Dual Interface**: Choose between command-line arguments or interactive menus
- **Complete API Coverage**: Access all Topstep API endpoints
- **Backtesting Framework**: Test trading strategies with historical data
- **Strategy Library**: Built-in RSI Mean Reversion, Buy & Hold, and Moving Average strategies
- **Parameter Optimization**: Grid search optimization for strategy parameters
- **Technical Indicators**: RSI, SMA, ATR, MACD, Bollinger Bands, and more
- **Risk Management**: Position sizing, stop losses, and profit targets
- **User-Friendly Date Input**: Supports multiple date formats (MM/DD/YYYY, M/D/YY, YYYY-MM-DD)
- **Automatic Timezone Handling**: Converts between ET/CT/MT/PT and UTC
- **Secure Authentication**: Token-based authentication with local storage
- **Multiple Output Formats**: JSON and formatted table output
- **Historical Data**: Retrieve bars, trades, and market data

## Quick Start

1. **Install Dependencies**
```bash
./setup.sh
```

2. **Activate Environment**
```bash
source venv/bin/activate
```

3. **Install Package**
```bash
pip install -e .
```

4. **Run Interactive CLI**
```bash
topstep-interactive
```

5. **Or Use Command Line**
```bash
topstep-cli account search --format table
```

## Authentication

### Method 1: Interactive Setup
Run the interactive CLI and follow the authentication menu to log in with your Topstep credentials.

### Method 2: Command Line
```bash
# Login (will prompt for credentials)
topstep-cli auth login

# Check status
topstep-cli auth status
```

## Backtesting Framework

The CLI includes a comprehensive backtesting framework for testing trading strategies:

### Quick Backtest
```bash
# Run RSI Mean Reversion strategy
topstep-cli backtest run -s MES -sd 2024-01-01 -ed 2024-01-31 -tf 5m

# Compare multiple strategies
topstep-cli backtest compare -s MES -sd 2024-01-01 -ed 2024-01-31

# Parameter optimization
topstep-cli backtest optimize -s MES -sd 2024-01-01 -ed 2024-01-31 \
  --rsi-start 10 --rsi-end 20 --sma-start 15 --sma-end 25
```

### Interactive Backtesting
```bash
topstep-interactive
# Navigate to: Main Menu > Backtesting
```

### Available Strategies
- **RSI Mean Reversion**: Entry based on RSI oversold/overbought levels with SMA filter
- **Buy and Hold**: Simple benchmark strategy
- **Moving Average Crossover**: Fast/slow MA crossover signals

### Key Features
- Real-time data from Topstep API
- Multiple timeframes (1m, 5m, 15m, 1h, 1d)
- Risk management with position sizing
- Performance analytics (Sharpe ratio, drawdown, win rate)
- Parameter optimization
- Results export to JSON

For detailed backtesting documentation, see [BACKTESTING.md](BACKTESTING.md).

## Usage Examples

### Account Management
```bash
# List all accounts
topstep-cli account search --format table

# Get trades for specific account
topstep-cli trade search -a 12345 --format table
```

### Historical Data
```bash
# Get recent bars
topstep-cli history bars -c "CON.F.US.MNQ.U25" \
  --start-date "8/15/25" --end-date "8/16/25" \
  --unit Minute --unit-number 5 --limit 50

# Flexible date formats supported
topstep-cli history bars -c "CON.F.US.MNQ.U25" \
  --start-date "2025-08-15" --start-time "09:30" \
  --end-date "2025-08-15" --end-time "16:00"
```

### Order Management
```bash
# Search orders
topstep-cli order search -a 12345

# Search open positions  
topstep-cli position open -a 12345
```

## Interactive CLI

The interactive CLI provides a menu-driven interface:

```
============================================================
🚀 TOPSTEP API - INTERACTIVE CLI
============================================================
✅ Authenticated as: your_username
📡 API: https://api.topstepx.com
============================================================

📋 MAIN MENU
---------
 1. 🔐 Authentication
 2. 📊 Account Management
 3. 📈 Contract Management
 4. 📦 Order Management
 5. 💼 Position Management
 6. 📉 Historical Data
 7. 💰 Trade Data
 8. � Backtesting
 9. �📡 API Status
 0. 🚪 Exit
```

## API Coverage

- **Authentication**: Login, logout, session validation
- **Accounts**: Search and retrieve account information
- **Contracts**: Search available trading contracts
- **Orders**: Place, cancel, modify, and search orders
- **Positions**: Open, close, and search positions
- **Historical Data**: Retrieve price bars and historical data
- **Trade Data**: Access trade history and analytics

## Configuration

The tool stores authentication tokens locally in `token.json` and supports configuration via `config.json`.

## Date and Time Handling

The tool supports flexible date input formats:
- `08/15/2025` or `8/15/25`
- `2025-08-15`
- `08-15-2025`

Time zones are automatically converted between:
- ET (Eastern Time)
- CT (Central Time) 
- MT (Mountain Time)
- PT (Pacific Time)
- UTC

## Requirements

- Python 3.7+
- See `requirements.txt` for package dependencies

## File Structure

```
topstep-api-cli/
├── api_client.py          # Core API client
├── topstep_cli.py         # Command-line interface
├── interactive_cli.py     # Interactive menu interface
├── requirements.txt       # Python dependencies
├── setup.sh              # Installation script
└── README.md             # This file
```

## Contributing

This is a boilerplate template. Customize and extend as needed for your specific use case.

## License

Please ensure compliance with Topstep API terms of service.
