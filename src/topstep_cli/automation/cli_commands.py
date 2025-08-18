"""
Automation CLI Commands

Command-line interface for trade automation functionality.
"""

import json
import time
from pathlib import Path
from typing import Optional

import click

from ..api_client import TopstepAPI
from .trade_automation import TradeAutomation, AutomationConfig, create_rsi_automation
from .risk_manager import RiskLimits


@click.group(name='automation')
def automation_group():
    """Trade automation commands"""
    pass


@automation_group.command()
@click.option('--symbol', '-s', default='CON.F.US.MNQ.U25', 
              help='Trading symbol')
@click.option('--strategy', default='RSI', 
              type=click.Choice(['RSI', 'MovingAverage']),
              help='Trading strategy')
@click.option('--paper/--live', default=True, 
              help='Paper trading mode (default: paper)')
@click.option('--capital', default=100000.0, type=float,
              help='Initial capital')
@click.option('--config-file', '-c', type=click.Path(),
              help='Configuration file path')
@click.option('--rsi-period', default=14, type=int,
              help='RSI period (for RSI strategy)')
@click.option('--rsi-oversold', default=30, type=int,
              help='RSI oversold threshold')
@click.option('--rsi-overbought', default=70, type=int,
              help='RSI overbought threshold')
@click.option('--risk-per-trade', default=0.01, type=float,
              help='Risk per trade (as decimal)')
@click.option('--max-trades-per-day', default=3, type=int,
              help='Maximum trades per day')
def start(symbol: str, strategy: str, paper: bool, capital: float,
          config_file: Optional[str], rsi_period: int, rsi_oversold: int,
          rsi_overbought: int, risk_per_trade: float, max_trades_per_day: int):
    """Start automated trading"""
    
    try:
        # Initialize API client
        api = TopstepAPI()
        if not api.is_authenticated():
            click.echo("❌ Not authenticated. Please login first.")
            return
        
        # Load or create configuration
        if config_file:
            automation = TradeAutomation(api)
            automation.load_config_from_file(config_file)
            click.echo(f"📋 Loaded configuration from {config_file}")
        else:
            # Create configuration from parameters
            strategy_params = {}
            if strategy == 'RSI':
                strategy_params = {
                    'rsi_period': rsi_period,
                    'rsi_oversold': rsi_oversold,
                    'rsi_overbought': rsi_overbought,
                    'risk_per_trade': risk_per_trade,
                    'max_trades_per_day': max_trades_per_day
                }
            
            config = AutomationConfig(
                strategy_name=strategy,
                strategy_params=strategy_params,
                symbols=[symbol],
                paper_trading=paper,
                initial_capital=capital
            )
            
            automation = TradeAutomation(api, config)
        
        # Start automation
        if automation.start_automation():
            click.echo("✅ Trade automation started successfully")
            click.echo(f"   Strategy: {automation.config.strategy_name}")
            click.echo(f"   Symbol: {', '.join(automation.config.symbols)}")
            click.echo(f"   Mode: {'PAPER' if automation.config.paper_trading else 'LIVE'}")
            
            # Monitor for a bit then exit
            click.echo("\n👀 Monitoring for 60 seconds... (Press Ctrl+C to stop)")
            try:
                automation.monitor_status(duration_minutes=1, check_interval=10)
            except KeyboardInterrupt:
                click.echo("\n⏹️  Monitoring stopped")
            
            # Ask if user wants to keep running
            if click.confirm("Keep automation running in background?"):
                click.echo("🔄 Automation will continue running...")
                click.echo("Use 'automation status' to check status")
                click.echo("Use 'automation stop' to stop automation")
            else:
                automation.stop_automation()
        else:
            click.echo("❌ Failed to start automation")
            
    except Exception as e:
        click.echo(f"❌ Error: {e}")


@automation_group.command()
def stop():
    """Stop all running automation"""
    click.echo("⏹️  Stopping automation...")
    click.echo("ℹ️  Note: This is a placeholder - implement session persistence")


@automation_group.command()
@click.option('--duration', '-d', default=60, type=int,
              help='Monitoring duration in minutes')
@click.option('--interval', '-i', default=30, type=int,
              help='Check interval in seconds')
def monitor(duration: int, interval: int):
    """Monitor running automation"""
    click.echo(f"👀 Monitoring automation for {duration} minutes...")
    click.echo("ℹ️  Note: This is a placeholder - implement session persistence")


@automation_group.command()
def status():
    """Show automation status"""
    click.echo("📊 Automation Status")
    click.echo("ℹ️  Note: This is a placeholder - implement session persistence")


@automation_group.command()
@click.option('--reason', '-r', default="Manual emergency stop",
              help='Reason for emergency stop')
def emergency_stop(reason: str):
    """Trigger emergency stop"""
    if click.confirm(f"🚨 EMERGENCY STOP: {reason}\nAre you sure?"):
        click.echo("🚨 Emergency stop triggered!")
        click.echo("ℹ️  Note: This is a placeholder - implement session persistence")


@automation_group.command()
@click.option('--output-dir', '-o', type=click.Path(),
              help='Output directory for config files')
def create_configs(output_dir: Optional[str]):
    """Create sample configuration files"""
    
    if output_dir:
        config_dir = Path(output_dir)
    else:
        config_dir = Path.home() / ".topstep-cli" / "automation"
    
    config_dir.mkdir(parents=True, exist_ok=True)
    
    # Create sample configurations
    configs = {
        'rsi_conservative.json': {
            'strategy_name': 'RSI',
            'strategy_params': {
                'rsi_period': 21,
                'rsi_oversold': 25,
                'rsi_overbought': 75,
                'risk_per_trade': 0.005,
                'max_trades_per_day': 2
            },
            'symbols': ['CON.F.US.MNQ.U25'],
            'timeframe': '1m',
            'paper_trading': True,
            'initial_capital': 100000.0,
            'enable_risk_management': True
        },
        
        'rsi_aggressive.json': {
            'strategy_name': 'RSI',
            'strategy_params': {
                'rsi_period': 10,
                'rsi_oversold': 35,
                'rsi_overbought': 65,
                'risk_per_trade': 0.02,
                'max_trades_per_day': 5
            },
            'symbols': ['CON.F.US.MNQ.U25'],
            'timeframe': '1m',
            'paper_trading': True,
            'initial_capital': 100000.0,
            'enable_risk_management': True
        },
        
        'rsi_multi_symbol.json': {
            'strategy_name': 'RSI',
            'strategy_params': {
                'rsi_period': 14,
                'rsi_oversold': 30,
                'rsi_overbought': 70,
                'risk_per_trade': 0.01,
                'max_trades_per_day': 3
            },
            'symbols': ['CON.F.US.MNQ.U25', 'CON.F.US.ES.U25'],
            'timeframe': '1m',
            'paper_trading': True,
            'initial_capital': 100000.0,
            'enable_risk_management': True
        }
    }
    
    created_files = []
    for filename, config in configs.items():
        filepath = config_dir / filename
        with open(filepath, 'w') as f:
            json.dump(config, f, indent=2)
        created_files.append(str(filepath))
    
    click.echo(f"✅ Created {len(created_files)} sample configuration files:")
    for filepath in created_files:
        click.echo(f"   📄 {filepath}")
    
    click.echo(f"\n📖 Usage examples:")
    click.echo(f"   topstep-cli automation start -c {created_files[0]}")
    click.echo(f"   topstep-cli automation start -c {created_files[1]}")


@automation_group.command()
@click.option('--symbol', '-s', default='CON.F.US.MNQ.U25',
              help='Trading symbol')
@click.option('--duration', '-d', default=5, type=int,
              help='Test duration in minutes')
@click.option('--speed', default=10.0, type=float,
              help='Simulation speed multiplier')
def test_rsi(symbol: str, duration: int, speed: float):
    """Test RSI strategy with simulated data"""
    
    try:
        # Initialize API client
        api = TopstepAPI()
        if not api.is_authenticated():
            click.echo("❌ Not authenticated. Please login first.")
            return
        
        click.echo(f"🧪 Testing RSI strategy on {symbol}")
        click.echo(f"   Duration: {duration} minutes")
        click.echo(f"   Speed: {speed}x")
        
        # Create test configuration
        config = AutomationConfig(
            strategy_name="RSI",
            strategy_params={
                'rsi_period': 14,
                'rsi_oversold': 30,
                'rsi_overbought': 70,
                'risk_per_trade': 0.01,
                'max_trades_per_day': 10
            },
            symbols=[symbol],
            paper_trading=True,
            initial_capital=100000.0,
            use_simulated_data=True,
            simulation_speed=speed,
            update_interval=1.0  # Faster updates for testing
        )
        
        # Create and start automation
        automation = TradeAutomation(api, config)
        
        if automation.start_automation():
            click.echo("✅ Test automation started")
            
            # Monitor the test
            try:
                automation.monitor_status(duration_minutes=duration, check_interval=10)
                
                # Show final results
                performance = automation.get_performance_summary()
                click.echo("\n📊 Test Results:")
                click.echo(f"   Initial Capital: ${performance['initial_capital']:,.2f}")
                click.echo(f"   Final Value: ${performance['current_value']:,.2f}")
                click.echo(f"   Total Return: ${performance['total_return']:+,.2f} ({performance['return_percentage']:+.2f}%)")
                click.echo(f"   Total Trades: {performance['total_trades']}")
                click.echo(f"   Fill Rate: {performance['fill_rate']:.1f}%")
                
            except KeyboardInterrupt:
                click.echo("\n⏹️  Test stopped by user")
            
            automation.stop_automation()
        else:
            click.echo("❌ Failed to start test automation")
            
    except Exception as e:
        click.echo(f"❌ Error: {e}")


@automation_group.command()
@click.option('--output', '-o', type=click.Path(),
              help='Output file path')
def export_sample_config(output: Optional[str]):
    """Export a sample automation configuration file"""
    
    if not output:
        output = "automation_config_sample.json"
    
    # Create comprehensive sample config
    sample_config = {
        "strategy_name": "RSI",
        "strategy_params": {
            "rsi_period": 14,
            "sma_period": 20,
            "atr_period": 14,
            "rsi_oversold": 30,
            "rsi_overbought": 70,
            "risk_per_trade": 0.01,
            "atr_volatility_filter": 0.005,
            "stop_atr_multiplier": 1.0,
            "target_atr_multiplier": 2.0,
            "max_trades_per_day": 3
        },
        "symbols": ["CON.F.US.MNQ.U25"],
        "timeframe": "1m",
        "paper_trading": True,
        "initial_capital": 100000.0,
        "enable_risk_management": True,
        "risk_limits": {
            "max_position_size": 5,
            "max_total_positions": 10,
            "max_position_value": 50000.0,
            "daily_loss_limit": 1000.0,
            "max_drawdown_pct": 5.0,
            "max_consecutive_losses": 5,
            "max_sector_exposure": 0.3,
            "max_correlation_exposure": 0.5,
            "trading_start_time": "09:30",
            "trading_end_time": "16:00",
            "forced_close_time": "15:55",
            "max_volatility_threshold": 0.05,
            "min_liquidity_threshold": 1000
        },
        "update_interval": 60.0,
        "use_simulated_data": False,
        "simulation_speed": 1.0
    }
    
    try:
        with open(output, 'w') as f:
            json.dump(sample_config, f, indent=2)
        
        click.echo(f"✅ Sample configuration exported to: {output}")
        click.echo(f"\n📖 Usage:")
        click.echo(f"   topstep-cli automation start -c {output}")
        click.echo(f"\n✏️  Edit the file to customize your automation settings")
        
    except Exception as e:
        click.echo(f"❌ Error exporting config: {e}")


@automation_group.command()
@click.argument('config_file', type=click.Path(exists=True))
def validate_config(config_file: str):
    """Validate an automation configuration file"""
    
    try:
        with open(config_file, 'r') as f:
            data = json.load(f)
        
        click.echo(f"🔍 Validating configuration: {config_file}")
        
        # Basic validation
        errors = []
        warnings = []
        
        # Required fields
        required_fields = ['strategy_name', 'symbols', 'paper_trading']
        for field in required_fields:
            if field not in data:
                errors.append(f"Missing required field: {field}")
        
        # Strategy validation
        if 'strategy_name' in data:
            valid_strategies = ['RSI', 'MovingAverage']
            if data['strategy_name'] not in valid_strategies:
                errors.append(f"Invalid strategy: {data['strategy_name']}. Valid options: {valid_strategies}")
        
        # Symbol validation
        if 'symbols' in data:
            if not isinstance(data['symbols'], list) or len(data['symbols']) == 0:
                errors.append("Symbols must be a non-empty list")
        
        # Risk limits validation
        if 'risk_limits' in data:
            risk_limits = data['risk_limits']
            if 'daily_loss_limit' in risk_limits and risk_limits['daily_loss_limit'] <= 0:
                errors.append("Daily loss limit must be positive")
            if 'max_drawdown_pct' in risk_limits and risk_limits['max_drawdown_pct'] <= 0:
                warnings.append("Max drawdown percentage should be positive")
        
        # Capital validation
        if 'initial_capital' in data and data['initial_capital'] <= 0:
            errors.append("Initial capital must be positive")
        
        # Show results
        if errors:
            click.echo("❌ Configuration has errors:")
            for error in errors:
                click.echo(f"   • {error}")
        else:
            click.echo("✅ Configuration is valid")
        
        if warnings:
            click.echo("⚠️  Warnings:")
            for warning in warnings:
                click.echo(f"   • {warning}")
        
        # Show summary
        click.echo(f"\n📋 Configuration Summary:")
        click.echo(f"   Strategy: {data.get('strategy_name', 'Unknown')}")
        click.echo(f"   Symbols: {', '.join(data.get('symbols', []))}")
        click.echo(f"   Mode: {'PAPER' if data.get('paper_trading', True) else 'LIVE'}")
        click.echo(f"   Capital: ${data.get('initial_capital', 0):,.2f}")
        click.echo(f"   Risk Management: {'ENABLED' if data.get('enable_risk_management', True) else 'DISABLED'}")
        
        return len(errors) == 0
        
    except json.JSONDecodeError as e:
        click.echo(f"❌ Invalid JSON format: {e}")
        return False
    except Exception as e:
        click.echo(f"❌ Error validating config: {e}")
        return False


if __name__ == '__main__':
    automation_group()
