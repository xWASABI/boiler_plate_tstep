#!/usr/bin/env python3
"""
RSI Automation Demo

Demonstrates how to set up and run automated RSI trading with custom parameters.
"""

import time
from datetime import datetime
from pathlib import Path

from src.topstep_cli.api_client import TopstepAPI
from src.topstep_cli.automation.trade_automation import (
    TradeAutomation, 
    AutomationConfig, 
    create_rsi_automation,
    quick_start_rsi_automation
)


def demo_rsi_automation():
    """Demo RSI automation with custom parameters"""
    print("🎯 RSI Automation Demo")
    print("=" * 50)
    
    # Note: In real usage, you would use actual credentials
    print("ℹ️  This demo uses paper trading mode")
    print("ℹ️  For live trading, provide real API credentials")
    
    # Initialize API client (you would use real credentials here)
    api = TopstepAPI()
    
    # For demo purposes, we'll create a mock authentication
    print("🔐 Setting up demo authentication...")
    # In real usage: api.login_with_api_key(username, api_key)
    
    # Create RSI automation configuration
    print("\n⚙️  Creating RSI automation configuration...")
    
    # Custom RSI parameters for your strategy
    rsi_params = {
        'rsi_period': 14,
        'sma_period': 20,
        'atr_period': 14,
        'rsi_oversold': 30,
        'rsi_overbought': 70,
        'risk_per_trade': 0.01,  # 1% risk per trade
        'atr_volatility_filter': 0.005,
        'stop_atr_multiplier': 1.0,  # Stop at 1 ATR
        'target_atr_multiplier': 2.0,  # Target at 2 ATR
        'max_trades_per_day': 3,
        'core_trading_start': '09:30',
        'core_trading_end': '16:00',
        'close_time': '15:55'
    }
    
    # Create automation configuration
    config = AutomationConfig(
        strategy_name="RSI",
        strategy_params=rsi_params,
        symbols=["CON.F.US.MNQ.U25"],  # Micro NASDAQ futures
        timeframe="1m",
        paper_trading=True,  # IMPORTANT: Start with paper trading!
        initial_capital=100000.0,
        enable_risk_management=True,
        update_interval=60.0  # Check every minute
    )
    
    # Create automation instance
    automation = TradeAutomation(api, config)
    
    # Show configuration
    print(f"📋 Configuration:")
    print(f"   Strategy: {config.strategy_name}")
    print(f"   Symbol: {', '.join(config.symbols)}")
    print(f"   RSI Period: {rsi_params['rsi_period']}")
    print(f"   RSI Oversold: {rsi_params['rsi_oversold']}")
    print(f"   RSI Overbought: {rsi_params['rsi_overbought']}")
    print(f"   Risk per Trade: {rsi_params['risk_per_trade']*100}%")
    print(f"   Max Trades/Day: {rsi_params['max_trades_per_day']}")
    print(f"   Mode: {'PAPER' if config.paper_trading else 'LIVE'}")
    
    # Save configuration for future use
    config_dir = Path.home() / ".topstep-cli" / "automation"
    config_dir.mkdir(parents=True, exist_ok=True)
    
    config_file = config_dir / "my_rsi_strategy.json"
    automation.save_config_to_file(str(config_file))
    print(f"💾 Configuration saved to: {config_file}")
    
    # Note about starting automation
    print(f"\n🚀 To start automation:")
    print(f"1. First authenticate with Topstep API:")
    print(f"   topstep-cli auth login-key -u YOUR_USERNAME -k YOUR_API_KEY")
    print(f"")
    print(f"2. Then start automation:")
    print(f"   topstep-cli automation start -c {config_file}")
    print(f"")
    print(f"3. Or start with command line parameters:")
    print(f"   topstep-cli automation start \\")
    print(f"     --symbol CON.F.US.MNQ.U25 \\")
    print(f"     --strategy RSI \\")
    print(f"     --rsi-period {rsi_params['rsi_period']} \\")
    print(f"     --rsi-oversold {rsi_params['rsi_oversold']} \\")
    print(f"     --rsi-overbought {rsi_params['rsi_overbought']} \\")
    print(f"     --risk-per-trade {rsi_params['risk_per_trade']} \\")
    print(f"     --max-trades-per-day {rsi_params['max_trades_per_day']} \\")
    print(f"     --paper")
    
    # Show monitoring commands
    print(f"\n📊 Monitoring commands:")
    print(f"   topstep-cli automation status")
    print(f"   topstep-cli automation monitor --duration 60")
    print(f"   topstep-cli automation stop")
    print(f"   topstep-cli automation emergency-stop")
    
    # Show testing command
    print(f"\n🧪 Testing commands:")
    print(f"   topstep-cli automation test-rsi --symbol CON.F.US.MNQ.U25 --duration 5")
    
    print(f"\n✅ Demo complete!")
    print(f"🔗 Next steps:")
    print(f"   1. Get your Topstep API credentials")
    print(f"   2. Test with paper trading first")
    print(f"   3. Monitor performance carefully")
    print(f"   4. Only switch to live trading after thorough testing")


def create_sample_configs():
    """Create sample configuration files"""
    print("📄 Creating sample configuration files...")
    
    config_dir = Path.home() / ".topstep-cli" / "automation"
    config_dir.mkdir(parents=True, exist_ok=True)
    
    # Conservative RSI strategy
    conservative_config = AutomationConfig(
        strategy_name="RSI",
        strategy_params={
            'rsi_period': 21,
            'rsi_oversold': 25,
            'rsi_overbought': 75,
            'risk_per_trade': 0.005,  # 0.5% risk
            'max_trades_per_day': 2,
            'stop_atr_multiplier': 0.8,
            'target_atr_multiplier': 2.5
        },
        symbols=["CON.F.US.MNQ.U25"],
        paper_trading=True,
        initial_capital=100000.0
    )
    
    # Aggressive RSI strategy  
    aggressive_config = AutomationConfig(
        strategy_name="RSI",
        strategy_params={
            'rsi_period': 10,
            'rsi_oversold': 35,
            'rsi_overbought': 65,
            'risk_per_trade': 0.02,  # 2% risk
            'max_trades_per_day': 5,
            'stop_atr_multiplier': 1.2,
            'target_atr_multiplier': 1.8
        },
        symbols=["CON.F.US.MNQ.U25"],
        paper_trading=True,
        initial_capital=100000.0
    )
    
    # Multi-symbol RSI strategy
    multi_symbol_config = AutomationConfig(
        strategy_name="RSI",
        strategy_params={
            'rsi_period': 14,
            'rsi_oversold': 30,
            'rsi_overbought': 70,
            'risk_per_trade': 0.01,
            'max_trades_per_day': 3
        },
        symbols=["CON.F.US.MNQ.U25", "CON.F.US.ES.U25"],
        paper_trading=True,
        initial_capital=100000.0
    )
    
    # Save configurations
    configs = {
        'rsi_conservative.json': conservative_config,
        'rsi_aggressive.json': aggressive_config,
        'rsi_multi_symbol.json': multi_symbol_config
    }
    
    for filename, config in configs.items():
        filepath = config_dir / filename
        
        # Create temporary automation to save config
        api = TopstepAPI()
        automation = TradeAutomation(api, config)
        automation.save_config_to_file(str(filepath))
        
        print(f"✅ Created: {filepath}")
    
    print(f"\n📖 Usage examples:")
    for filename in configs.keys():
        filepath = config_dir / filename
        print(f"   topstep-cli automation start -c {filepath}")


def show_rsi_strategy_explanation():
    """Explain how the RSI strategy works"""
    print("📚 RSI Mean Reversion Strategy Explanation")
    print("=" * 50)
    
    print("🎯 Strategy Logic:")
    print("   • RSI (Relative Strength Index) measures overbought/oversold conditions")
    print("   • RSI values range from 0 to 100")
    print("   • Values below 30 typically indicate oversold (potential buy)")
    print("   • Values above 70 typically indicate overbought (potential sell)")
    print("")
    
    print("📊 Entry Conditions:")
    print("   • LONG: RSI < oversold threshold AND price > SMA")
    print("   • SHORT: RSI > overbought threshold AND price < SMA")
    print("   • Uses SMA filter to avoid counter-trend trades")
    print("")
    
    print("🛡️  Risk Management:")
    print("   • Stop loss: Entry price ± (ATR × stop_multiplier)")
    print("   • Take profit: Entry price ± (ATR × target_multiplier)")
    print("   • Position size based on risk per trade")
    print("   • Maximum trades per day limit")
    print("")
    
    print("⚙️  Key Parameters:")
    print("   • rsi_period: RSI calculation period (default: 14)")
    print("   • rsi_oversold: Oversold threshold (default: 30)")
    print("   • rsi_overbought: Overbought threshold (default: 70)")
    print("   • sma_period: SMA filter period (default: 20)")
    print("   • atr_period: ATR calculation period (default: 14)")
    print("   • risk_per_trade: Risk per trade as % of capital (default: 1%)")
    print("   • stop_atr_multiplier: Stop distance in ATR units (default: 1.0)")
    print("   • target_atr_multiplier: Target distance in ATR units (default: 2.0)")
    print("")
    
    print("⏰ Time Filters:")
    print("   • Only trades during core trading hours (9:30 AM - 4:00 PM)")
    print("   • Forces position closure before market close (3:55 PM)")
    print("   • Resets daily trade counter each day")
    print("")
    
    print("🔧 Customization Tips:")
    print("   • Lower RSI thresholds = more frequent signals")
    print("   • Higher RSI thresholds = fewer but stronger signals")
    print("   • Shorter RSI period = more responsive to price changes")
    print("   • Longer RSI period = smoother, less noisy signals")
    print("   • Adjust risk_per_trade based on your risk tolerance")


if __name__ == "__main__":
    print("🤖 Topstep RSI Automation System")
    print("=" * 50)
    
    # Show strategy explanation
    show_rsi_strategy_explanation()
    print("\n")
    
    # Run demo
    demo_rsi_automation()
    print("\n")
    
    # Create sample configs
    create_sample_configs()
    
    print("\n🎉 Setup complete!")
    print("📖 Check the sample configurations and customize as needed")
    print("🔐 Remember to authenticate first: topstep-cli auth login-key")
    print("🧪 Always test with paper trading before going live!")
