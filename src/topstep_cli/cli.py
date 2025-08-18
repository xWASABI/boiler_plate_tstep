#!/usr/bin/env python3
"""
Topstep API CLI Tool
A command-line interface for testing Topstep API endpoints with authentication support.
"""

import os
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
import requests
import click
from tabulate import tabulate

from .api_client import TopstepAPI, TokenInfo, API_BASE_URL

# Try to import backtesting commands (optional dependency)
try:
    from .backtesting.cli_commands import add_backtest_commands
    BACKTESTING_AVAILABLE = True
except ImportError:
    BACKTESTING_AVAILABLE = False
    def add_backtest_commands(cli):
        pass  # No-op if backtesting not available

# Try to import automation commands (optional dependency)
try:
    from .automation.cli_commands import automation_group
    AUTOMATION_AVAILABLE = True
except ImportError:
    AUTOMATION_AVAILABLE = False
    automation_group = None


# Global API client instance
api = TopstepAPI()


def require_auth(f):
    """Decorator to ensure user is authenticated before calling function"""
    def wrapper(*args, **kwargs):
        if not api.is_authenticated():
            click.echo("❌ Not authenticated. Please login first using 'topstep-cli auth login'")
            sys.exit(1)
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    wrapper.__doc__ = f.__doc__
    return wrapper


def format_response(response: requests.Response, format_type: str = 'json') -> None:
    """Format and display API response"""
    try:
        if response.status_code == 200:
            data = response.json()
            if format_type == 'table' and isinstance(data, dict):
                # Try to format as table if data contains arrays
                for key, value in data.items():
                    if isinstance(value, list) and value:
                        click.echo(f"\n📊 {key.title()}:")
                        if isinstance(value[0], dict):
                            headers = list(value[0].keys())
                            rows = [list(item.values()) for item in value]
                            click.echo(tabulate(rows, headers=headers, tablefmt='grid'))
                        else:
                            for item in value:
                                click.echo(f"  • {item}")
                    elif not isinstance(value, list):
                        click.echo(f"{key}: {value}")
            else:
                click.echo(json.dumps(data, indent=2))
        else:
            click.echo(f"❌ Request failed with status {response.status_code}")
            try:
                error_data = response.json()
                click.echo(json.dumps(error_data, indent=2))
            except:
                click.echo(response.text)
    except json.JSONDecodeError:
        click.echo(response.text)


@click.group()
@click.option('--verbose', '-v', is_flag=True, help='Enable verbose output')
def cli(verbose):
    """Topstep API CLI Tool - Test all API endpoints with authentication"""
    if verbose:
        click.echo(f"🔧 API Base URL: {API_BASE_URL}")
        if api.is_authenticated():
            username = api.token_info.username or "user"
            click.echo(f"✅ Authenticated as: {username}")


@cli.group()
def auth():
    """Authentication commands"""
    pass


@auth.command()
@click.option('--username', '-u', prompt='Username', help='Username')
@click.option('--password', '-p', prompt='Password', hide_input=True, help='Password')
@click.option('--device-id', prompt='Device ID', help='Device ID')
@click.option('--app-id', prompt='Application ID', help='Application ID')
@click.option('--verify-key', prompt='Verification key', help='Verification key')
def login(username, password, device_id, app_id, verify_key):
    """Login with username and password"""
    if api.login_with_password(username, password, device_id, app_id, verify_key):
        click.echo("✅ Login successful!")
    else:
        click.echo("❌ Login failed!")
        sys.exit(1)


@auth.command()
@click.option('--username', '-u', prompt='Username', help='Username')
@click.option('--api-key', '-k', prompt='API Key', hide_input=True, help='API Key')
def login_key(username, api_key):
    """Login with API key"""
    if api.login_with_api_key(username, api_key):
        click.echo("✅ Login successful!")
    else:
        click.echo("❌ Login failed!")
        sys.exit(1)


@auth.command()
@require_auth
def validate():
    """Validate current session"""
    if api.validate_session():
        click.echo("✅ Session is valid")
    else:
        click.echo("❌ Session validation failed")
        sys.exit(1)


@auth.command()
@require_auth
def logout():
    """Logout current session"""
    if api.logout():
        click.echo("✅ Logged out successfully")
    else:
        click.echo("❌ Logout failed")


@auth.command()
def status():
    """Show authentication status"""
    if api.is_authenticated():
        username = api.token_info.username or "user"
        click.echo(f"✅ Authenticated as: {username}")
        if api.token_info.expires_at:
            click.echo(f"📅 Token expires: {api.token_info.expires_at}")
    else:
        click.echo("❌ Not authenticated")


@cli.group()
def account():
    """Account management commands"""
    pass


@account.command()
@click.option('--active-only', '-a', is_flag=True, help='Show only active accounts')
@click.option('--format', '-f', type=click.Choice(['json', 'table']), default='table', help='Output format')
@require_auth
def search(active_only, format):
    """Search for accounts"""
    payload = {"onlyActiveAccounts": active_only}
    response = api.make_authenticated_request('POST', '/api/Account/search', json=payload)
    format_response(response, format)


@cli.group()
def contract():
    """Contract management commands"""
    pass


@contract.command()
@click.option('--search-text', '-s', help='Search text for contracts')
@click.option('--live', '-l', is_flag=True, default=True, help='Search live contracts')
@click.option('--format', '-f', type=click.Choice(['json', 'table']), default='table', help='Output format')
@require_auth
def search(search_text, live, format):
    """Search for contracts"""
    payload = {"live": live}
    if search_text:
        payload["searchText"] = search_text
    response = api.make_authenticated_request('POST', '/api/Contract/search', json=payload)
    format_response(response, format)


@contract.command()
@click.option('--contract-id', '-c', required=True, help='Contract ID to search for')
@click.option('--format', '-f', type=click.Choice(['json', 'table']), default='json', help='Output format')
@require_auth
def get_by_id(contract_id, format):
    """Get contract by ID"""
    payload = {"contractId": contract_id}
    response = api.make_authenticated_request('POST', '/api/Contract/searchById', json=payload)
    format_response(response, format)


@contract.command()
@click.option('--live', '-l', is_flag=True, default=True, help='Show live contracts')
@click.option('--format', '-f', type=click.Choice(['json', 'table']), default='table', help='Output format')
@require_auth
def available(live, format):
    """List available contracts"""
    payload = {"live": live}
    response = api.make_authenticated_request('POST', '/api/Contract/available', json=payload)
    format_response(response, format)


@cli.group()
def order():
    """Order management commands"""
    pass


@order.command()
@click.option('--account-id', '-a', type=int, required=True, help='Account ID')
@click.option('--start-time', '-s', help='Start timestamp (ISO format)')
@click.option('--end-time', '-e', help='End timestamp (ISO format)')
@click.option('--format', '-f', type=click.Choice(['json', 'table']), default='table', help='Output format')
@require_auth
def search(account_id, start_time, end_time, format):
    """Search for orders"""
    payload = {"accountId": account_id}
    
    if start_time:
        payload["startTimestamp"] = start_time
    else:
        # Default to last 30 days
        start_date = datetime.now() - timedelta(days=30)
        payload["startTimestamp"] = start_date.isoformat()
    
    if end_time:
        payload["endTimestamp"] = end_time
    
    response = api.make_authenticated_request('POST', '/api/Order/search', json=payload)
    format_response(response, format)


@order.command()
@click.option('--account-id', '-a', type=int, required=True, help='Account ID')
@click.option('--format', '-f', type=click.Choice(['json', 'table']), default='table', help='Output format')
@require_auth
def open(account_id, format):
    """Search for open orders"""
    payload = {"accountId": account_id}
    response = api.make_authenticated_request('POST', '/api/Order/searchOpen', json=payload)
    format_response(response, format)


@order.command()
@click.option('--account-id', '-a', type=int, required=True, help='Account ID')
@click.option('--contract-id', '-c', required=True, help='Contract ID')
@click.option('--order-type', '-t', type=click.Choice(['Market', 'Limit', 'Stop', 'StopLimit', 'TrailingStop']), 
              default='Market', help='Order type')
@click.option('--side', '-s', type=click.Choice(['Bid', 'Ask']), required=True, help='Order side (Bid=Buy, Ask=Sell)')
@click.option('--size', type=int, required=True, help='Order size')
@click.option('--limit-price', type=float, help='Limit price (for Limit and StopLimit orders)')
@click.option('--stop-price', type=float, help='Stop price (for Stop and StopLimit orders)')
@click.option('--trail-price', type=float, help='Trail price (for TrailingStop orders)')
@click.option('--custom-tag', help='Custom tag for the order')
@require_auth
def place(account_id, contract_id, order_type, side, size, limit_price, stop_price, trail_price, custom_tag):
    """Place a new order"""
    # Map string values to API enums
    type_map = {'Market': 2, 'Limit': 1, 'Stop': 4, 'StopLimit': 3, 'TrailingStop': 5}
    side_map = {'Bid': 0, 'Ask': 1}
    
    payload = {
        "accountId": account_id,
        "contractId": contract_id,
        "type": type_map[order_type],
        "side": side_map[side],
        "size": size
    }
    
    if limit_price is not None:
        payload["limitPrice"] = limit_price
    if stop_price is not None:
        payload["stopPrice"] = stop_price
    if trail_price is not None:
        payload["trailPrice"] = trail_price
    if custom_tag:
        payload["customTag"] = custom_tag
    
    response = api.make_authenticated_request('POST', '/api/Order/place', json=payload)
    format_response(response)


@order.command()
@click.option('--account-id', '-a', type=int, required=True, help='Account ID')
@click.option('--order-id', '-o', type=int, required=True, help='Order ID to cancel')
@require_auth
def cancel(account_id, order_id):
    """Cancel an order"""
    payload = {
        "accountId": account_id,
        "orderId": order_id
    }
    response = api.make_authenticated_request('POST', '/api/Order/cancel', json=payload)
    format_response(response)


@order.command()
@click.option('--account-id', '-a', type=int, required=True, help='Account ID')
@click.option('--order-id', '-o', type=int, required=True, help='Order ID to modify')
@click.option('--size', type=int, help='New order size')
@click.option('--limit-price', type=float, help='New limit price')
@click.option('--stop-price', type=float, help='New stop price')
@click.option('--trail-price', type=float, help='New trail price')
@require_auth
def modify(account_id, order_id, size, limit_price, stop_price, trail_price):
    """Modify an order"""
    payload = {
        "accountId": account_id,
        "orderId": order_id
    }
    
    if size is not None:
        payload["size"] = size
    if limit_price is not None:
        payload["limitPrice"] = limit_price
    if stop_price is not None:
        payload["stopPrice"] = stop_price
    if trail_price is not None:
        payload["trailPrice"] = trail_price
    
    response = api.make_authenticated_request('POST', '/api/Order/modify', json=payload)
    format_response(response)


@cli.group()
def position():
    """Position management commands"""
    pass


@position.command()
@click.option('--account-id', '-a', type=int, required=True, help='Account ID')
@click.option('--format', '-f', type=click.Choice(['json', 'table']), default='table', help='Output format')
@require_auth
def open(account_id, format):
    """Search for open positions"""
    payload = {"accountId": account_id}
    response = api.make_authenticated_request('POST', '/api/Position/searchOpen', json=payload)
    format_response(response, format)


@position.command()
@click.option('--account-id', '-a', type=int, required=True, help='Account ID')
@click.option('--contract-id', '-c', required=True, help='Contract ID')
@require_auth
def close(account_id, contract_id):
    """Close a contract position"""
    payload = {
        "accountId": account_id,
        "contractId": contract_id
    }
    response = api.make_authenticated_request('POST', '/api/Position/closeContract', json=payload)
    format_response(response)


@position.command()
@click.option('--account-id', '-a', type=int, required=True, help='Account ID')
@click.option('--contract-id', '-c', required=True, help='Contract ID')
@click.option('--size', '-s', type=int, required=True, help='Size to close')
@require_auth
def partial_close(account_id, contract_id, size):
    """Partially close a contract position"""
    payload = {
        "accountId": account_id,
        "contractId": contract_id,
        "size": size
    }
    response = api.make_authenticated_request('POST', '/api/Position/partialCloseContract', json=payload)
    format_response(response)


@cli.group()
def history():
    """Historical data commands"""
    pass


@history.command()
@click.option('--contract-id', '-c', required=True, help='Contract ID')
@click.option('--live', '-l', is_flag=True, default=False, help='Use live data')
@click.option('--start-date', '-s', help='Start date (YYYY-MM-DD or MM/DD/YYYY)')
@click.option('--end-date', '-e', help='End date (YYYY-MM-DD or MM/DD/YYYY)')
@click.option('--start-time', help='Start time (HH:MM, defaults to 09:30 market open)')
@click.option('--end-time', help='End time (HH:MM, defaults to 16:00 market close)')
@click.option('--timezone', '-tz', default='ET', help='Timezone (ET, CT, MT, PT, UTC)')
@click.option('--unit', '-u', type=click.Choice(['Second', 'Minute', 'Hour', 'Day', 'Week', 'Month']), 
              default='Minute', help='Time unit')
@click.option('--unit-number', '-n', type=int, default=1, help='Number of units')
@click.option('--limit', type=int, default=100, help='Maximum number of bars')
@click.option('--include-partial', is_flag=True, help='Include partial bars')
@click.option('--format', '-f', type=click.Choice(['json', 'table']), default='table', help='Output format')
@require_auth
def bars(contract_id, live, start_date, end_date, start_time, end_time, timezone, unit, unit_number, limit, include_partial, format):
    """Retrieve historical bars with user-friendly date/time input"""
    from dateutil import parser
    import pytz
    
    unit_map = {'Second': 1, 'Minute': 2, 'Hour': 3, 'Day': 4, 'Week': 5, 'Month': 6}
    
    # Timezone mapping
    tz_map = {
        'ET': 'US/Eastern',
        'CT': 'US/Central', 
        'MT': 'US/Mountain',
        'PT': 'US/Pacific',
        'UTC': 'UTC'
    }
    
    user_tz = pytz.timezone(tz_map.get(timezone, 'US/Eastern'))
    utc_tz = pytz.UTC
    
    # Default time range to last 24 hours if not specified
    if not start_date:
        start_dt = datetime.now(user_tz) - timedelta(hours=24)
    else:
        # Parse user-friendly date formats
        try:
            if '/' in start_date:
                # Handle MM/DD/YYYY format
                start_dt = datetime.strptime(start_date, '%m/%d/%Y')
            else:
                # Handle YYYY-MM-DD format
                start_dt = datetime.strptime(start_date, '%Y-%m-%d')
            
            # Add time component
            if start_time:
                time_part = datetime.strptime(start_time, '%H:%M').time()
                start_dt = datetime.combine(start_dt.date(), time_part)
            else:
                # Default to market open (9:30 AM)
                start_dt = datetime.combine(start_dt.date(), datetime.strptime('09:30', '%H:%M').time())
            
            # Localize to user timezone
            start_dt = user_tz.localize(start_dt)
        except ValueError as e:
            click.echo(f"❌ Invalid start date format: {e}")
            click.echo("💡 Use formats like: 2025-08-14, 08/14/2025, or 8/14/25")
            return
    
    if not end_date:
        end_dt = datetime.now(user_tz)
    else:
        try:
            if '/' in end_date:
                end_dt = datetime.strptime(end_date, '%m/%d/%Y')
            else:
                end_dt = datetime.strptime(end_date, '%Y-%m-%d')
            
            if end_time:
                time_part = datetime.strptime(end_time, '%H:%M').time()
                end_dt = datetime.combine(end_dt.date(), time_part)
            else:
                # Default to market close (4:00 PM)
                end_dt = datetime.combine(end_dt.date(), datetime.strptime('16:00', '%H:%M').time())
            
            end_dt = user_tz.localize(end_dt)
        except ValueError as e:
            click.echo(f"❌ Invalid end date format: {e}")
            click.echo("💡 Use formats like: 2025-08-14, 08/14/2025, or 8/14/25")
            return
    
    # Convert to UTC for API
    start_utc = start_dt.astimezone(utc_tz).strftime('%Y-%m-%dT%H:%M:%SZ')
    end_utc = end_dt.astimezone(utc_tz).strftime('%Y-%m-%dT%H:%M:%SZ')
    
    click.echo(f"📅 Requesting data from {start_dt.strftime('%Y-%m-%d %H:%M %Z')} to {end_dt.strftime('%Y-%m-%d %H:%M %Z')}")
    
    payload = {
        "contractId": contract_id,
        "live": live,
        "startTime": start_utc,
        "endTime": end_utc,
        "unit": unit_map[unit],
        "unitNumber": unit_number,
        "limit": limit,
        "includePartialBar": include_partial
    }
    
    response = api.make_authenticated_request('POST', '/api/History/retrieveBars', json=payload)
    format_response(response, format)


@cli.group()
def trade():
    """Trade data commands"""
    pass


@trade.command()
@click.option('--account-id', '-a', type=int, required=True, help='Account ID')
@click.option('--start-time', '-s', help='Start timestamp (ISO format)')
@click.option('--end-time', '-e', help='End timestamp (ISO format)')
@click.option('--format', '-f', type=click.Choice(['json', 'table']), default='table', help='Output format')
@require_auth
def search(account_id, start_time, end_time, format):
    """Search for half-turn trades"""
    payload = {"accountId": account_id}
    
    if start_time:
        payload["startTimestamp"] = start_time
    if end_time:
        payload["endTimestamp"] = end_time
    
    response = api.make_authenticated_request('POST', '/api/Trade/search', json=payload)
    format_response(response, format)


@cli.command()
def ping():
    """Check API status"""
    try:
        response = requests.get(f"{API_BASE_URL}/api/Status/ping")
        if response.status_code == 200:
            click.echo(f"✅ API is responsive: {response.text}")
        else:
            click.echo(f"❌ API returned status {response.status_code}")
    except requests.RequestException as e:
        click.echo(f"❌ Failed to reach API: {e}")


def main():
    """Main CLI entry point"""
    # Add backtesting commands to CLI if available
    if BACKTESTING_AVAILABLE:
        add_backtest_commands(cli)
    
    # Add automation commands to CLI if available
    if AUTOMATION_AVAILABLE and automation_group:
        cli.add_command(automation_group)
    
    cli(obj={'api_client': api})


if __name__ == '__main__':
    main()
