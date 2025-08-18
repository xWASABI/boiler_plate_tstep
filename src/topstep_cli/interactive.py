#!/usr/bin/env python3
"""
Interactive Topstep API CLI
A menu-driven interface for testing Topstep API endpoints.
"""

import os
import sys
import json
from datetime import datetime, timedelta
from pathlib import Path
import subprocess

# Import the existing API client
from .api_client import TopstepAPI, API_BASE_URL
from tabulate import tabulate
import pytz

# Check if backtesting is available
try:
    from .backtesting.data_handler import DataHandler
    from .backtesting.portfolio import Portfolio
    from .backtesting.strategy import RSIMeanReversionStrategy, BuyAndHoldStrategy, MovingAverageCrossStrategy
    from .backtesting.backtest_engine import BacktestEngine, run_strategy_comparison
    BACKTESTING_AVAILABLE = True
except ImportError:
    BACKTESTING_AVAILABLE = False


def format_response(response, format_type='json'):
    """Format and display API response"""
    try:
        if response.status_code == 200:
            data = response.json()
            if format_type == 'table' and isinstance(data, dict):
                # Try to format as table if data contains arrays
                for key, value in data.items():
                    if isinstance(value, list) and value:
                        print(f"\n📊 {key.title()}:")
                        if isinstance(value[0], dict):
                            headers = list(value[0].keys())
                            rows = [list(item.values()) for item in value]
                            print(tabulate(rows, headers=headers, tablefmt='grid'))
                        else:
                            for item in value:
                                print(f"  • {item}")
                    elif not isinstance(value, list):
                        print(f"{key}: {value}")
            else:
                print(json.dumps(data, indent=2))
        else:
            print(f"❌ Request failed with status {response.status_code}")
            try:
                error_data = response.json()
                print(json.dumps(error_data, indent=2))
            except:
                print(response.text)
    except json.JSONDecodeError:
        print(response.text)

class InteractiveTopstepCLI:
    def __init__(self):
        self.api = TopstepAPI()
        self.clear_screen()
        
    def clear_screen(self):
        """Clear terminal screen"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def print_header(self):
        """Print application header"""
        print("=" * 60)
        print("🚀 TOPSTEP API - INTERACTIVE CLI")
        print("=" * 60)
        if self.api.is_authenticated():
            username = self.api.token_info.username or "user"
            print(f"✅ Authenticated as: {username}")
        else:
            print("❌ Not authenticated")
        print(f"📡 API: {API_BASE_URL}")
        print("=" * 60)
        print()
    
    def print_menu(self, title, options):
        """Print a menu with numbered options"""
        print(f"📋 {title}")
        print("-" * len(title))
        for i, option in enumerate(options, 1):
            print(f"{i:2}. {option}")
        print(f"{len(options)+1:2}. 🔙 Back to Main Menu")
        print(f" 0. 🚪 Exit")
        print()
    
    def get_user_choice(self, max_option):
        """Get user's menu choice"""
        while True:
            try:
                choice = input("👉 Enter your choice: ").strip()
                if choice == '0':
                    return 0
                choice = int(choice)
                if 1 <= choice <= max_option:
                    return choice
                else:
                    print(f"❌ Please enter a number between 0 and {max_option}")
            except ValueError:
                print("❌ Please enter a valid number")
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")
                sys.exit(0)
    
    def pause(self):
        """Pause and wait for user input"""
        input("\n📎 Press Enter to continue...")
    
    def get_input(self, prompt, required=True):
        """Get input from user"""
        while True:
            try:
                value = input(f"📝 {prompt}: ").strip()
                if value or not required:
                    return value
                print("❌ This field is required")
            except KeyboardInterrupt:
                return None
    
    def get_int_input(self, prompt, required=True):
        """Get integer input from user"""
        while True:
            try:
                value = input(f"📝 {prompt}: ").strip()
                if not value and not required:
                    return None
                return int(value)
            except ValueError:
                print("❌ Please enter a valid number")
            except KeyboardInterrupt:
                return None
    
    def get_float_input(self, prompt, required=True):
        """Get float input from user"""
        while True:
            try:
                value = input(f"📝 {prompt}: ").strip()
                if not value and not required:
                    return None
                return float(value)
            except ValueError:
                print("❌ Please enter a valid decimal number")
            except KeyboardInterrupt:
                return None
    
    def get_user_friendly_datetime(self, prompt, default_time=None, timezone='ET'):
        """Get date and time from user in friendly format"""
        from dateutil import parser
        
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
        
        print(f"\n📅 {prompt}")
        print("💡 Date formats: 2025-08-14, 08/14/2025, 8/14/25")
        print("💡 Leave blank for default")
        
        date_str = input("📝 Date: ").strip()
        if not date_str:
            if default_time:
                dt = default_time
            else:
                dt = datetime.now(user_tz)
        else:
            try:
                if '/' in date_str:
                    # Handle MM/DD/YYYY, M/D/YYYY, MM/DD/YY, M/D/YY formats
                    parts = date_str.split('/')
                    if len(parts) == 3:
                        month, day, year = parts
                        month = int(month)
                        day = int(day)
                        year = int(year)
                        
                        # Handle 2-digit years
                        if year < 100:
                            year = year + 2000 if year < 50 else year + 1900
                        
                        dt = datetime(year, month, day)
                    else:
                        raise ValueError("Invalid date format")
                else:
                    # Handle YYYY-MM-DD format
                    dt = datetime.strptime(date_str, '%Y-%m-%d')
            except ValueError:
                print("❌ Invalid date format")
                return None
        
        # Get time
        print("💡 Time format: HH:MM (24-hour) or leave blank for default")
        time_str = input("📝 Time: ").strip()
        
        if time_str:
            try:
                time_part = datetime.strptime(time_str, '%H:%M').time()
                dt = datetime.combine(dt.date(), time_part)
            except ValueError:
                print("❌ Invalid time format")
                return None
        else:
            # Use default time if provided
            if default_time and hasattr(default_time, 'time'):
                dt = datetime.combine(dt.date(), default_time.time())
        
        # Localize to user timezone
        if dt.tzinfo is None:
            dt = user_tz.localize(dt)
        
        # Convert to UTC for API
        utc_dt = dt.astimezone(utc_tz)
        
        print(f"📅 Selected: {dt.strftime('%Y-%m-%d %H:%M %Z')}")
        
        return utc_dt.strftime('%Y-%m-%dT%H:%M:%SZ')

    def run_api_request(self, func, *args, **kwargs):
        """Execute API request and handle response"""
        try:
            print("🔄 Making API request...")
            response = func(*args, **kwargs)
            format_response(response, 'table')
            return True
        except Exception as e:
            print(f"❌ Error: {e}")
            return False
    
    def main_menu(self):
        """Display main menu"""
        while True:
            self.clear_screen()
            self.print_header()
            
            options = [
                "🔐 Authentication",
                "📊 Account Management", 
                "📈 Contract Management",
                "📦 Order Management",
                "💼 Position Management", 
                "📉 Historical Data",
                "💰 Trade Data",
                "📈 Backtesting",
                "🤖 Trade Automation",
                "📡 API Status"
            ]
            
            self.print_menu("MAIN MENU", options)
            choice = self.get_user_choice(len(options) + 1)
            
            if choice == 0:
                print("\n👋 Goodbye!")
                break
            elif choice == 1:
                self.auth_menu()
            elif choice == 2:
                self.account_menu()
            elif choice == 3:
                self.contract_menu()
            elif choice == 4:
                self.order_menu()
            elif choice == 5:
                self.position_menu()
            elif choice == 6:
                self.history_menu()
            elif choice == 7:
                self.trade_menu()
            elif choice == 8:
                self.backtest_menu()
            elif choice == 9:
                self.automation_menu()
            elif choice == 10:
                self.status_menu()
            elif choice == len(options) + 1:
                continue
    
    def auth_menu(self):
        """Authentication menu"""
        while True:
            self.clear_screen()
            self.print_header()

            options = [
                "🗝️  Login with API Key (Simple - Username + API Key only)",
                "🔐 Login with Username/Password (Advanced - Needs app credentials)",
                "✅ Validate Session",
                "📊 Show Auth Status",
                "🚪 Logout"
            ]
            
            self.print_menu("AUTHENTICATION", options)
            choice = self.get_user_choice(len(options) + 1)
            
            if choice == 0:
                break
            elif choice == 1:
                self.login_api_key()
            elif choice == 2:
                self.login_password()
            elif choice == 3:
                self.validate_session()
            elif choice == 4:
                self.show_auth_status()
            elif choice == 5:
                self.logout()
            elif choice == len(options) + 1:
                break
            
            if choice != 4:  # Don't pause for status display
                self.pause()
    
    def login_password(self):
        """Login with username and password"""
        print("\n🔑 Login with Username/Password")
        print("-" * 35)
        print("⚠️  Advanced method - requires:")
        print("   • Username")
        print("   • Password")
        print("   • Device ID")
        print("   • App ID")
        print("   • Verify Key")
        print("   Most users should use API key login instead.")
        print()
        
        username = self.get_input("Username")
        if not username:
            return
            
        password = self.get_input("Password (hidden)")
        if not password:
            return
            
        device_id = self.get_input("Device ID", required=False) or "CLI-Interactive-001"
        app_id = self.get_input("App ID")
        if not app_id:
            return
            
        verify_key = self.get_input("Verify Key")
        if not verify_key:
            return
        
        print("\n🔄 Logging in...")
        if self.api.login_with_password(username, password, device_id, app_id, verify_key):
            print("✅ Login successful!")
        else:
            print("❌ Login failed!")
    
    def login_api_key(self):
        """Login with API key"""
        print("\n🗝️  Login with API Key")
        print("-" * 25)
        print("ℹ️  This method only requires:")
        print("   • Username")
        print("   • API Key")
        print()
        
        username = self.get_input("Username")
        if not username:
            return
            
        api_key = self.get_input("API Key")
        if not api_key:
            return
        
        print("\n🔄 Logging in...")
        if self.api.login_with_api_key(username, api_key):
            print("✅ Login successful!")
        else:
            print("❌ Login failed!")
    
    def validate_session(self):
        """Validate current session"""
        if not self.api.is_authenticated():
            print("❌ Not authenticated. Please login first.")
            return
            
        print("\n✅ Validating session...")
        if self.api.validate_session():
            print("✅ Session is valid")
        else:
            print("❌ Session validation failed")
    
    def show_auth_status(self):
        """Show authentication status"""
        print("\n📊 Authentication Status")
        print("-" * 25)
        
        if self.api.is_authenticated():
            username = self.api.token_info.username or "user"
            print(f"✅ Authenticated as: {username}")
            if self.api.token_info.expires_at:
                print(f"📅 Token expires: {self.api.token_info.expires_at}")
        else:
            print("❌ Not authenticated")
    
    def logout(self):
        """Logout current session"""
        if not self.api.is_authenticated():
            print("❌ Not authenticated")
            return
            
        print("\n🚪 Logging out...")
        if self.api.logout():
            print("✅ Logged out successfully")
        else:
            print("❌ Logout failed")
    
    def require_auth(self):
        """Check if user is authenticated"""
        if not self.api.is_authenticated():
            print("❌ This action requires authentication. Please login first.")
            self.pause()
            return False
        return True
    
    def account_menu(self):
        """Account management menu"""
        while True:
            self.clear_screen()
            self.print_header()
            
            options = [
                "📋 Search All Accounts",
                "📋 Search Active Accounts Only"
            ]
            
            self.print_menu("ACCOUNT MANAGEMENT", options)
            choice = self.get_user_choice(len(options) + 1)
            
            if choice == 0:
                break
            elif choice == 1:
                self.search_accounts(active_only=False)
            elif choice == 2:
                self.search_accounts(active_only=True)
            elif choice == len(options) + 1:
                break
            
            self.pause()
    
    def search_accounts(self, active_only=False):
        """Search for accounts"""
        if not self.require_auth():
            return
            
        print(f"\n📋 Searching {'Active ' if active_only else ''}Accounts")
        print("-" * 30)
        
        payload = {"onlyActiveAccounts": active_only}
        response = self.api.make_authenticated_request('POST', '/api/Account/search', json=payload)
        format_response(response, 'table')
    
    def contract_menu(self):
        """Contract management menu"""
        while True:
            self.clear_screen()
            self.print_header()
            
            options = [
                "📈 Search All Contracts",
                "🔍 Search Contracts by Text",
                "📝 Get Contract by ID",
                "📊 List Available Contracts"
            ]
            
            self.print_menu("CONTRACT MANAGEMENT", options)
            choice = self.get_user_choice(len(options) + 1)
            
            if choice == 0:
                break
            elif choice == 1:
                self.search_contracts()
            elif choice == 2:
                self.search_contracts_by_text()
            elif choice == 3:
                self.get_contract_by_id()
            elif choice == 4:
                self.list_available_contracts()
            elif choice == len(options) + 1:
                break
            
            self.pause()
    
    def search_contracts(self):
        """Search all contracts"""
        if not self.require_auth():
            return
            
        print("\n📈 Searching All Contracts")
        print("-" * 30)
        
        payload = {"live": True}
        response = self.api.make_authenticated_request('POST', '/api/Contract/search', json=payload)
        format_response(response, 'table')
    
    def search_contracts_by_text(self):
        """Search contracts by text"""
        if not self.require_auth():
            return
            
        print("\n🔍 Search Contracts by Text")
        print("-" * 30)
        
        search_text = self.get_input("Search text (e.g., 'ES', 'NQ')")
        if not search_text:
            return
            
        payload = {"live": True, "searchText": search_text}
        response = self.api.make_authenticated_request('POST', '/api/Contract/search', json=payload)
        format_response(response, 'table')
    
    def get_contract_by_id(self):
        """Get contract by ID"""
        if not self.require_auth():
            return
            
        print("\n📝 Get Contract by ID")
        print("-" * 25)
        
        contract_id = self.get_input("Contract ID (e.g., 'ESZ23')")
        if not contract_id:
            return
            
        payload = {"contractId": contract_id}
        response = self.api.make_authenticated_request('POST', '/api/Contract/searchById', json=payload)
        format_response(response, 'json')
    
    def list_available_contracts(self):
        """List available contracts"""
        if not self.require_auth():
            return
            
        print("\n📊 Available Contracts")
        print("-" * 25)
        
        payload = {"live": True}
        response = self.api.make_authenticated_request('POST', '/api/Contract/available', json=payload)
        format_response(response, 'table')
    
    def order_menu(self):
        """Order management menu"""
        while True:
            self.clear_screen()
            self.print_header()
            
            options = [
                "📋 Search Orders",
                "📊 View Open Orders",
                "➕ Place New Order",
                "❌ Cancel Order",
                "✏️  Modify Order"
            ]
            
            self.print_menu("ORDER MANAGEMENT", options)
            choice = self.get_user_choice(len(options) + 1)
            
            if choice == 0:
                break
            elif choice == 1:
                self.search_orders()
            elif choice == 2:
                self.view_open_orders()
            elif choice == 3:
                self.place_order()
            elif choice == 4:
                self.cancel_order()
            elif choice == 5:
                self.modify_order()
            elif choice == len(options) + 1:
                break
            
            self.pause()
    
    def search_orders(self):
        """Search orders"""
        if not self.require_auth():
            return
            
        print("\n📋 Search Orders")
        print("-" * 20)
        
        account_id = self.get_int_input("Account ID")
        if account_id is None:
            return
            
        # Default to last 30 days
        start_date = datetime.now() - timedelta(days=30)
        payload = {
            "accountId": account_id,
            "startTimestamp": start_date.isoformat()
        }
        
        response = self.api.make_authenticated_request('POST', '/api/Order/search', json=payload)
        format_response(response, 'table')
    
    def view_open_orders(self):
        """View open orders"""
        if not self.require_auth():
            return
            
        print("\n📊 Open Orders")
        print("-" * 15)
        
        account_id = self.get_int_input("Account ID")
        if account_id is None:
            return
            
        payload = {"accountId": account_id}
        response = self.api.make_authenticated_request('POST', '/api/Order/searchOpen', json=payload)
        format_response(response, 'table')
    
    def place_order(self):
        """Place new order"""
        if not self.require_auth():
            return
            
        print("\n➕ Place New Order")
        print("-" * 20)
        
        account_id = self.get_int_input("Account ID")
        if account_id is None:
            return
            
        contract_id = self.get_input("Contract ID (e.g., 'ESZ23')")
        if not contract_id:
            return
        
        print("\nOrder Types:")
        print("1. Market")
        print("2. Limit") 
        print("3. Stop")
        print("4. StopLimit")
        print("5. TrailingStop")
        
        order_type_choice = self.get_user_choice(5)
        if order_type_choice == 0:
            return
            
        type_map = {1: 2, 2: 1, 3: 4, 4: 3, 5: 5}  # Menu choice to API enum
        order_type = type_map[order_type_choice]
        
        print("\nOrder Side:")
        print("1. Buy (Bid)")
        print("2. Sell (Ask)")
        
        side_choice = self.get_user_choice(2)
        if side_choice == 0:
            return
            
        side = 0 if side_choice == 1 else 1  # 0=Bid, 1=Ask
        
        size = self.get_int_input("Order size")
        if size is None:
            return
        
        payload = {
            "accountId": account_id,
            "contractId": contract_id,
            "type": order_type,
            "side": side,
            "size": size
        }
        
        # Get additional prices if needed
        if order_type in [1, 3]:  # Limit or StopLimit
            limit_price = self.get_float_input("Limit price", required=False)
            if limit_price is not None:
                payload["limitPrice"] = limit_price
        
        if order_type in [3, 4]:  # Stop or StopLimit
            stop_price = self.get_float_input("Stop price", required=False)
            if stop_price is not None:
                payload["stopPrice"] = stop_price
        
        if order_type == 5:  # TrailingStop
            trail_price = self.get_float_input("Trail price", required=False)
            if trail_price is not None:
                payload["trailPrice"] = trail_price
        
        custom_tag = self.get_input("Custom tag (optional)", required=False)
        if custom_tag:
            payload["customTag"] = custom_tag
        
        print("\n🔄 Placing order...")
        response = self.api.make_authenticated_request('POST', '/api/Order/place', json=payload)
        format_response(response, 'json')
    
    def cancel_order(self):
        """Cancel order"""
        if not self.require_auth():
            return
            
        print("\n❌ Cancel Order")
        print("-" * 15)
        
        account_id = self.get_int_input("Account ID")
        if account_id is None:
            return
            
        order_id = self.get_int_input("Order ID to cancel")
        if order_id is None:
            return
        
        payload = {
            "accountId": account_id,
            "orderId": order_id
        }
        
        print("\n🔄 Cancelling order...")
        response = self.api.make_authenticated_request('POST', '/api/Order/cancel', json=payload)
        format_response(response, 'json')
    
    def modify_order(self):
        """Modify order"""
        if not self.require_auth():
            return
            
        print("\n✏️  Modify Order")
        print("-" * 15)
        
        account_id = self.get_int_input("Account ID")
        if account_id is None:
            return
            
        order_id = self.get_int_input("Order ID to modify")
        if order_id is None:
            return
        
        payload = {
            "accountId": account_id,
            "orderId": order_id
        }
        
        # Optional modifications
        size = self.get_int_input("New size (optional)", required=False)
        if size is not None:
            payload["size"] = size
            
        limit_price = self.get_float_input("New limit price (optional)", required=False)
        if limit_price is not None:
            payload["limitPrice"] = limit_price
            
        stop_price = self.get_float_input("New stop price (optional)", required=False)
        if stop_price is not None:
            payload["stopPrice"] = stop_price
            
        trail_price = self.get_float_input("New trail price (optional)", required=False)
        if trail_price is not None:
            payload["trailPrice"] = trail_price
        
        print("\n🔄 Modifying order...")
        response = self.api.make_authenticated_request('POST', '/api/Order/modify', json=payload)
        format_response(response, 'json')
    
    def position_menu(self):
        """Position management menu"""
        while True:
            self.clear_screen()
            self.print_header()
            
            options = [
                "📊 View Open Positions",
                "❌ Close Position",
                "✂️  Partially Close Position"
            ]
            
            self.print_menu("POSITION MANAGEMENT", options)
            choice = self.get_user_choice(len(options) + 1)
            
            if choice == 0:
                break
            elif choice == 1:
                self.view_open_positions()
            elif choice == 2:
                self.close_position()
            elif choice == 3:
                self.partial_close_position()
            elif choice == len(options) + 1:
                break
            
            self.pause()
    
    def view_open_positions(self):
        """View open positions"""
        if not self.require_auth():
            return
            
        print("\n📊 Open Positions")
        print("-" * 20)
        
        account_id = self.get_int_input("Account ID")
        if account_id is None:
            return
            
        payload = {"accountId": account_id}
        response = self.api.make_authenticated_request('POST', '/api/Position/searchOpen', json=payload)
        format_response(response, 'table')
    
    def close_position(self):
        """Close position"""
        if not self.require_auth():
            return
            
        print("\n❌ Close Position")
        print("-" * 20)
        
        account_id = self.get_int_input("Account ID")
        if account_id is None:
            return
            
        contract_id = self.get_input("Contract ID")
        if not contract_id:
            return
        
        payload = {
            "accountId": account_id,
            "contractId": contract_id
        }
        
        print("\n🔄 Closing position...")
        response = self.api.make_authenticated_request('POST', '/api/Position/closeContract', json=payload)
        format_response(response, 'json')
    
    def partial_close_position(self):
        """Partially close position"""
        if not self.require_auth():
            return
            
        print("\n✂️  Partially Close Position")
        print("-" * 30)
        
        account_id = self.get_int_input("Account ID")
        if account_id is None:
            return
            
        contract_id = self.get_input("Contract ID")
        if not contract_id:
            return
            
        size = self.get_int_input("Size to close")
        if size is None:
            return
        
        payload = {
            "accountId": account_id,
            "contractId": contract_id,
            "size": size
        }
        
        print("\n🔄 Partially closing position...")
        response = self.api.make_authenticated_request('POST', '/api/Position/partialCloseContract', json=payload)
        format_response(response, 'json')
    
    def history_menu(self):
        """Historical data menu"""
        while True:
            self.clear_screen()
            self.print_header()
            
            options = [
                "📉 Get Recent Bars (Last 24h)",
                "📊 Get Custom Date Range Bars",
                "⚡ Get Minute Bars",
                "🕐 Get Hourly Bars",
                "📅 Get Daily Bars"
            ]
            
            self.print_menu("HISTORICAL DATA", options)
            choice = self.get_user_choice(len(options) + 1)
            
            if choice == 0:
                break
            elif choice == 1:
                self.get_recent_bars()
            elif choice == 2:
                self.get_custom_bars()
            elif choice == 3:
                self.get_minute_bars()
            elif choice == 4:
                self.get_hourly_bars()
            elif choice == 5:
                self.get_daily_bars()
            elif choice == len(options) + 1:
                break
            
            self.pause()
    
    def get_recent_bars(self):
        """Get recent bars (last trading day)"""
        if not self.require_auth():
            return
            
        print("\n📉 Recent Bars (Last Trading Day)")
        print("-" * 35)
        
        contract_id = self.get_input("Contract ID (e.g., 'CON.F.US.MNQ.U25')")
        if not contract_id:
            return
        
        # Use ET timezone and convert to UTC for API  
        user_tz = pytz.timezone('US/Eastern')
        utc_tz = pytz.UTC
        
        # Get the most recent trading day (August 15th in this case)
        end_dt = datetime(2025, 8, 15, 16, 0, 0)  # 4:00 PM ET market close
        start_dt = datetime(2025, 8, 15, 9, 30, 0)  # 9:30 AM ET market open
        
        # Localize to ET timezone
        start_dt = user_tz.localize(start_dt)
        end_dt = user_tz.localize(end_dt)
        
        start_time = start_dt.astimezone(utc_tz).strftime('%Y-%m-%dT%H:%M:%SZ')
        end_time = end_dt.astimezone(utc_tz).strftime('%Y-%m-%dT%H:%M:%SZ')
        
        print(f"📅 Getting data from {start_dt.strftime('%Y-%m-%d %H:%M %Z')} to {end_dt.strftime('%Y-%m-%d %H:%M %Z')}")
        
        payload = {
            "contractId": contract_id,
            "live": False,  # Use historical data, not live
            "startTime": start_time,
            "endTime": end_time,
            "unit": 2,  # Minute
            "unitNumber": 5,
            "limit": 50,
            "includePartialBar": False
        }
        
        response = self.api.make_authenticated_request('POST', '/api/History/retrieveBars', json=payload)
        format_response(response, 'table')
    
    def get_custom_bars(self):
        """Get bars for custom date range"""
        if not self.require_auth():
            return
            
        print("\n📊 Custom Date Range Bars")
        print("-" * 30)
        
        contract_id = self.get_input("Contract ID")
        if not contract_id:
            return
        
        # Use user-friendly date input with defaults to market hours
        user_tz = pytz.timezone('US/Eastern')
        market_open = datetime.now(user_tz).replace(hour=9, minute=30, second=0, microsecond=0)
        market_close = datetime.now(user_tz).replace(hour=16, minute=0, second=0, microsecond=0)
        
        start_time = self.get_user_friendly_datetime("Start Date/Time", market_open)
        if not start_time:
            return
            
        end_time = self.get_user_friendly_datetime("End Date/Time", market_close)
        if not end_time:
            return
        
        print("\nTime Units:")
        print("1. Minute")
        print("2. Hour") 
        print("3. Day")
        
        unit_choice = self.get_user_choice(3)
        if unit_choice == 0:
            return
        
        unit_map = {1: 2, 2: 3, 3: 4}  # Minute, Hour, Day
        unit = unit_map[unit_choice]
        
        unit_number = self.get_int_input("Unit number (e.g., 5 for 5-minute bars)", required=True)
        if not unit_number:
            return
            
        max_bars = self.get_int_input("Max number of bars", required=False) or 100
        
        payload = {
            "contractId": contract_id,
            "live": False,  # Use historical data, not live
            "startTime": start_time,
            "endTime": end_time,
            "unit": unit,
            "unitNumber": unit_number,
            "limit": max_bars,
            "includePartialBar": False
        }
        
        response = self.api.make_authenticated_request('POST', '/api/History/retrieveBars', json=payload)
        format_response(response, 'table')
    
    def get_minute_bars(self):
        """Get minute bars"""
        self._get_bars_by_unit("Minute", 2, 1)
    
    def get_hourly_bars(self):
        """Get hourly bars"""
        self._get_bars_by_unit("Hourly", 3, 1)
    
    def get_daily_bars(self):
        """Get daily bars"""
        self._get_bars_by_unit("Daily", 4, 1)
    
    def _get_bars_by_unit(self, unit_name, unit_code, unit_number):
        """Helper method to get bars by time unit"""
        if not self.require_auth():
            return
            
        print(f"\n📊 {unit_name} Bars")
        print("-" * 25)
        
        contract_id = self.get_input("Contract ID")
        if not contract_id:
            return
        
        limit = self.get_int_input("Number of bars") or 20
        
        # Default to last 24 hours for minute/hourly, last 30 days for daily
        hours_back = 24 if unit_code <= 3 else 24 * 30
        start_time = (datetime.now() - timedelta(hours=hours_back)).isoformat()
        end_time = datetime.now().isoformat()
        
        payload = {
            "contractId": contract_id,
            "live": False,  # Use historical data, not live
            "startTime": start_time,
            "endTime": end_time,
            "unit": unit_code,
            "unitNumber": unit_number,
            "limit": limit,
            "includePartialBar": False
        }
        
        response = self.api.make_authenticated_request('POST', '/api/History/retrieveBars', json=payload)
        format_response(response, 'table')
    
    def trade_menu(self):
        """Trade data menu"""
        while True:
            self.clear_screen()
            self.print_header()
            
            options = [
                "💰 Search Recent Trades",
                "📅 Search Trades by Date Range"
            ]
            
            self.print_menu("TRADE DATA", options)
            choice = self.get_user_choice(len(options) + 1)
            
            if choice == 0:
                break
            elif choice == 1:
                self.search_recent_trades()
            elif choice == 2:
                self.search_trades_by_date()
            elif choice == len(options) + 1:
                break
            
            self.pause()
    
    def search_recent_trades(self):
        """Search recent trades"""
        if not self.require_auth():
            return
            
        print("\n💰 Recent Trades")
        print("-" * 20)
        
        account_id = self.get_int_input("Account ID")
        if account_id is None:
            return
            
        payload = {"accountId": account_id}
        response = self.api.make_authenticated_request('POST', '/api/Trade/search', json=payload)
        format_response(response, 'table')
    
    def search_trades_by_date(self):
        """Search trades by date range"""
        if not self.require_auth():
            return
            
        print("\n📅 Trades by Date Range")
        print("-" * 25)
        
        account_id = self.get_int_input("Account ID")
        if account_id is None:
            return
        
        start_time = self.get_input("Start time (YYYY-MM-DDTHH:MM:SS)", required=False)
        end_time = self.get_input("End time (YYYY-MM-DDTHH:MM:SS)", required=False)
        
        payload = {"accountId": account_id}
        if start_time:
            payload["startTimestamp"] = start_time
        if end_time:
            payload["endTimestamp"] = end_time
        
        response = self.api.make_authenticated_request('POST', '/api/Trade/search', json=payload)
        format_response(response, 'table')
    
    def status_menu(self):
        """API status menu"""
        self.clear_screen()
        self.print_header()
        
        print("📡 API Status Check")
        print("-" * 20)
        
        try:
            import requests
            response = requests.get(f"{API_BASE_URL}/api/Status/ping")
            if response.status_code == 200:
                print(f"✅ API is responsive: {response.text}")
            else:
                print(f"❌ API returned status {response.status_code}")
        except Exception as e:
            print(f"❌ Failed to reach API: {e}")
        
        self.pause()

    def backtest_menu(self):
        """Backtesting menu"""
        if not BACKTESTING_AVAILABLE:
            print("❌ Backtesting framework not available")
            print("📦 Install required dependencies: pip install pandas numpy")
            self.pause()
            return
            
        if not self.api.is_authenticated():
            print("❌ Please login first to access backtesting features")
            self.pause()
            return
            
        while True:
            self.clear_screen()
            self.print_header()

            options = [
                "🚀 Run RSI Mean Reversion Strategy",
                "🔄 Compare Multiple Strategies", 
                "⚙️  RSI Strategy with Custom Parameters",
                "🔍 Parameter Optimization",
                "📊 Quick Test with Sample Data",
                "📂 Load and View Saved Results"
            ]
            
            self.print_menu("BACKTESTING", options)
            choice = self.get_user_choice(len(options) + 1)
            
            if choice == 0:
                return
            elif choice == 1:
                self.run_rsi_backtest()
            elif choice == 2:
                self.run_strategy_comparison()
            elif choice == 3:
                self.run_custom_rsi_backtest()
            elif choice == 4:
                self.run_parameter_optimization()
            elif choice == 5:
                self.run_quick_test()
            elif choice == 6:
                self.load_saved_results()
            elif choice == len(options) + 1:
                return
    
    def run_rsi_backtest(self):
        """Run RSI Mean Reversion backtest"""
        print("🚀 RSI Mean Reversion Strategy Backtest")
        print("-" * 40)
        
        # Get parameters
        symbol = input("📈 Enter symbol (default: MES): ").strip() or "MES"
        start_date = input("📅 Enter start date (YYYY-MM-DD, default: 7 days ago): ").strip()
        if not start_date:
            start_date = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
        
        end_date = input("📅 Enter end date (YYYY-MM-DD, default: today): ").strip()
        if not end_date:
            end_date = datetime.now().strftime('%Y-%m-%d')
            
        timeframe = input("⏱️  Enter timeframe (1m/5m/15m/1h/1d, default: 15m): ").strip() or "15m"
        capital = input("💰 Enter initial capital (default: 100000): ").strip()
        capital = float(capital) if capital else 100000.0
        
        save_file = input("💾 Save results to file (optional): ").strip() or None
        
        print(f"\n🔄 Running backtest...")
        print(f"Symbol: {symbol}, Period: {start_date} to {end_date}")
        print(f"Timeframe: {timeframe}, Capital: ${capital:,.2f}")
        
        try:
            from .backtesting.data_handler import DataHandler
            from .backtesting.portfolio import Portfolio
            from .backtesting.strategy import RSIMeanReversionStrategy
            from .backtesting.backtest_engine import BacktestEngine
            
            # Create components
            data_handler = DataHandler(self.api)
            portfolio = Portfolio(capital)
            strategy = RSIMeanReversionStrategy()
            
            # Create and run backtest
            engine = BacktestEngine(capital)
            engine.set_data_handler(data_handler)
            engine.set_portfolio(portfolio)
            engine.set_strategy(strategy)
            
            results = engine.run_backtest(symbol, start_date, end_date, timeframe)
            engine.print_results()
            
            if save_file:
                engine.save_results(save_file)
                print(f"✅ Results saved to {save_file}")
                
        except Exception as e:
            print(f"❌ Backtest failed: {e}")
            print("💡 Tip: Try using a shorter date range or different timeframe")
            if "Unsupported timeframe" in str(e):
                print("📊 Supported timeframes: 1m, 5m, 15m, 1h, 1d")
        
        self.pause()
        
    def run_strategy_comparison(self):
        """Run strategy comparison"""
        print("🔄 Strategy Comparison")
        print("-" * 25)
        
        # Get parameters
        symbol = input("📈 Enter symbol (default: MES): ").strip() or "MES"
        start_date = input("📅 Enter start date (YYYY-MM-DD, default: 30 days ago): ").strip()
        if not start_date:
            start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        
        end_date = input("📅 Enter end date (YYYY-MM-DD, default: today): ").strip()
        if not end_date:
            end_date = datetime.now().strftime('%Y-%m-%d')
            
        timeframe = input("⏱️  Enter timeframe (1m/5m/15m/1h/1d, default: 5m): ").strip() or "5m"
        capital = input("💰 Enter initial capital (default: 100000): ").strip()
        capital = float(capital) if capital else 100000.0
        
        save_file = input("💾 Save comparison to file (optional): ").strip() or None
        
        print(f"\n🔄 Running strategy comparison...")
        print(f"Strategies: RSI Mean Reversion, Buy & Hold, MA Cross")
        
        try:
            from .backtesting.strategy import RSIMeanReversionStrategy, BuyAndHoldStrategy, MovingAverageCrossStrategy
            from .backtesting.backtest_engine import run_strategy_comparison
            
            strategies = [
                RSIMeanReversionStrategy(),
                BuyAndHoldStrategy(),
                MovingAverageCrossStrategy()
            ]
            
            results = run_strategy_comparison(
                strategies=strategies,
                symbol=symbol,
                start_date=start_date,
                end_date=end_date,
                timeframe=timeframe,
                initial_capital=capital
            )
            
            if save_file:
                import json
                comparison_data = {}
                for name, result in results.items():
                    comparison_data[name] = result.to_dict()
                    
                with open(save_file, 'w') as f:
                    json.dump(comparison_data, f, indent=2, default=str)
                    
                print(f"✅ Comparison saved to {save_file}")
                
        except Exception as e:
            print(f"❌ Strategy comparison failed: {e}")
        
        self.pause()
        
    def run_custom_rsi_backtest(self):
        """Run RSI backtest with custom parameters"""
        print("⚙️  RSI Strategy with Custom Parameters")
        print("-" * 38)
        
        # Get basic parameters
        symbol = input("📈 Enter symbol (default: MES): ").strip() or "MES"
        start_date = input("📅 Enter start date (YYYY-MM-DD, default: 30 days ago): ").strip()
        if not start_date:
            start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        
        end_date = input("📅 Enter end date (YYYY-MM-DD, default: today): ").strip()
        if not end_date:
            end_date = datetime.now().strftime('%Y-%m-%d')
            
        timeframe = input("⏱️  Enter timeframe (1m/5m/15m/1h/1d, default: 5m): ").strip() or "5m"
        capital = input("💰 Enter initial capital (default: 100000): ").strip()
        capital = float(capital) if capital else 100000.0
        
        # Get strategy parameters
        print("\n📊 Strategy Parameters:")
        rsi_period = input("RSI period (default: 14): ").strip()
        rsi_period = int(rsi_period) if rsi_period else 14
        
        sma_period = input("SMA period (default: 20): ").strip()
        sma_period = int(sma_period) if sma_period else 20
        
        rsi_oversold = input("RSI oversold level (default: 30): ").strip()
        rsi_oversold = int(rsi_oversold) if rsi_oversold else 30
        
        rsi_overbought = input("RSI overbought level (default: 70): ").strip()
        rsi_overbought = int(rsi_overbought) if rsi_overbought else 70
        
        risk_per_trade = input("Risk per trade (decimal, default: 0.01): ").strip()
        risk_per_trade = float(risk_per_trade) if risk_per_trade else 0.01
        
        save_file = input("💾 Save results to file (optional): ").strip() or None
        
        print(f"\n🔄 Running custom RSI backtest...")
        
        try:
            from .backtesting.data_handler import DataHandler
            from .backtesting.portfolio import Portfolio
            from .backtesting.strategy import RSIMeanReversionStrategy
            from .backtesting.backtest_engine import BacktestEngine
            
            # Create and configure strategy
            strategy = RSIMeanReversionStrategy()
            strategy.set_parameter('rsi_period', rsi_period)
            strategy.set_parameter('sma_period', sma_period)
            strategy.set_parameter('rsi_oversold', rsi_oversold)
            strategy.set_parameter('rsi_overbought', rsi_overbought)
            strategy.set_parameter('risk_per_trade', risk_per_trade)
            
            # Create components
            data_handler = DataHandler(self.api)
            portfolio = Portfolio(capital)
            
            # Create and run backtest
            engine = BacktestEngine(capital)
            engine.set_data_handler(data_handler)
            engine.set_portfolio(portfolio)
            engine.set_strategy(strategy)
            
            results = engine.run_backtest(symbol, start_date, end_date, timeframe)
            engine.print_results()
            
            if save_file:
                engine.save_results(save_file)
                print(f"✅ Results saved to {save_file}")
                
        except Exception as e:
            print(f"❌ Custom backtest failed: {e}")
        
        self.pause()
        
    def run_parameter_optimization(self):
        """Run parameter optimization"""
        print("🔍 Parameter Optimization")
        print("-" * 25)
        
        # Get parameters
        symbol = input("📈 Enter symbol (default: MES): ").strip() or "MES"
        start_date = input("📅 Enter start date (YYYY-MM-DD, default: 30 days ago): ").strip()
        if not start_date:
            start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        
        end_date = input("📅 Enter end date (YYYY-MM-DD, default: today): ").strip()
        if not end_date:
            end_date = datetime.now().strftime('%Y-%m-%d')
            
        timeframe = input("⏱️  Enter timeframe (1m/5m/15m/1h/1d, default: 5m): ").strip() or "5m"
        capital = input("💰 Enter initial capital (default: 100000): ").strip()
        capital = float(capital) if capital else 100000.0
        
        # Optimization ranges
        print("\n🔍 Optimization Ranges:")
        rsi_start = input("RSI period start (default: 10): ").strip()
        rsi_start = int(rsi_start) if rsi_start else 10
        
        rsi_end = input("RSI period end (default: 20): ").strip()
        rsi_end = int(rsi_end) if rsi_end else 20
        
        sma_start = input("SMA period start (default: 15): ").strip()
        sma_start = int(sma_start) if sma_start else 15
        
        sma_end = input("SMA period end (default: 25): ").strip()
        sma_end = int(sma_end) if sma_end else 25
        
        save_file = input("💾 Save optimization results to file (optional): ").strip() or None
        
        print(f"\n🔄 Running parameter optimization...")
        print(f"RSI range: {rsi_start}-{rsi_end}, SMA range: {sma_start}-{sma_end}")
        print("This may take several minutes...")
        
        try:
            from .backtesting.data_handler import DataHandler
            from .backtesting.portfolio import Portfolio
            from .backtesting.strategy import RSIMeanReversionStrategy
            from .backtesting.backtest_engine import BacktestEngine
            
            optimization_results = []
            best_return = float('-inf')
            best_params = None
            
            total_combinations = (rsi_end - rsi_start + 1) * (sma_end - sma_start + 1)
            current_combination = 0
            
            for rsi_period in range(rsi_start, rsi_end + 1):
                for sma_period in range(sma_start, sma_end + 1):
                    current_combination += 1
                    print(f"Testing {current_combination}/{total_combinations}: RSI={rsi_period}, SMA={sma_period}")
                    
                    try:
                        # Create strategy with parameters
                        strategy = RSIMeanReversionStrategy()
                        strategy.set_parameter('rsi_period', rsi_period)
                        strategy.set_parameter('sma_period', sma_period)
                        
                        # Create fresh components
                        data_handler = DataHandler(self.api)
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
                        print(f"Error with RSI={rsi_period}, SMA={sma_period}: {e}")
                        continue
            
            # Display results
            print("\n" + "=" * 80)
            print("OPTIMIZATION RESULTS")
            print("=" * 80)
            
            if best_params:
                print(f"Best Parameters: RSI={best_params['rsi_period']}, SMA={best_params['sma_period']}")
                print(f"Best Return: {best_return:.2f}%")
                
            # Sort by return and show top results
            optimization_results.sort(key=lambda x: x['total_return_pct'], reverse=True)
            
            print("\nTop 5 Results:")
            print(f"{'RSI':<5} {'SMA':<5} {'Return %':<10} {'Max DD %':<10} {'Sharpe':<8}")
            print("-" * 50)
            
            for result in optimization_results[:5]:
                print(f"{result['rsi_period']:<5} {result['sma_period']:<5} "
                      f"{result['total_return_pct']:<10.1f} {result['max_drawdown_pct']:<10.1f} "
                      f"{result['sharpe_ratio']:<8.2f}")
            
            if save_file:
                import json
                with open(save_file, 'w') as f:
                    json.dump(optimization_results, f, indent=2)
                print(f"\n✅ Optimization results saved to {save_file}")
                
        except Exception as e:
            print(f"❌ Parameter optimization failed: {e}")
        
        self.pause()
        
    def run_quick_test(self):
        """Run quick test with sample data"""
        print("📊 Quick Test with Sample Data")
        print("-" * 30)
        
        symbol = input("📈 Enter symbol (default: MES): ").strip() or "MES"
        days = input("📅 Number of days (default: 30): ").strip()
        days = int(days) if days else 30
        
        timeframe = input("⏱️  Enter timeframe (default: 5m): ").strip() or "5m"
        
        print(f"\n🔄 Running quick test...")
        print(f"Symbol: {symbol}, Days: {days}, Timeframe: {timeframe}")
        print("Note: Using mock data for demonstration")
        
        try:
            import pandas as pd
            import numpy as np
            from datetime import datetime, timedelta
            
            # Generate mock data
            end_date = datetime.now().date()
            start_date = end_date - timedelta(days=days)
            
            dates = pd.date_range(start=start_date, end=end_date, freq='5min')
            base_price = 4500.0
            
            # Random walk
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
            
            print(f"Generated {len(mock_data)} mock data points")
            print(f"Price range: ${mock_data['low'].min():.2f} - ${mock_data['high'].max():.2f}")
            
            # Simple performance calculation
            initial_price = mock_data['close'].iloc[0]
            final_price = mock_data['close'].iloc[-1]
            buy_hold_return = ((final_price / initial_price) - 1) * 100
            
            print(f"\nMock Results:")
            print(f"Initial Price: ${initial_price:.2f}")
            print(f"Final Price: ${final_price:.2f}")
            print(f"Buy & Hold Return: {buy_hold_return:.2f}%")
            
        except ImportError:
            print("❌ Quick test requires pandas and numpy")
            print("📦 Install with: pip install pandas numpy")
            
        except Exception as e:
            print(f"❌ Quick test failed: {e}")
        
        self.pause()
        
    def load_saved_results(self):
        """Load and display saved results"""
        print("📂 Load Saved Results")
        print("-" * 20)
        
        filename = input("📁 Enter results filename: ").strip()
        if not filename:
            print("❌ No filename provided")
            self.pause()
            return
            
        try:
            import json
            import os
            
            if not os.path.exists(filename):
                print(f"❌ File not found: {filename}")
                self.pause()
                return
                
            with open(filename, 'r') as f:
                data = json.load(f)
                
            # Check if single result or comparison
            if 'start_date' in data:
                # Single result
                print("\n" + "=" * 60)
                print("BACKTEST RESULTS")
                print("=" * 60)
                
                if data.get('start_date'):
                    print(f"Period: {data['start_date']} to {data['end_date']}")
                    
                print(f"Total Return: {data.get('total_return', 0):.2f} ({data.get('total_return_pct', 0):.2f}%)")
                print(f"Max Drawdown: {data.get('max_drawdown_pct', 0):.2f}%")
                print(f"Sharpe Ratio: {data.get('sharpe_ratio', 0):.3f}")
                print(f"Total Trades: {data.get('total_trades', 0)}")
                print(f"Win Rate: {data.get('win_rate', 0):.1f}%")
                
            else:
                # Comparison or optimization results
                print("\n" + "=" * 80)
                print("COMPARISON/OPTIMIZATION RESULTS")
                print("=" * 80)
                
                for name, result in data.items():
                    if isinstance(result, dict):
                        print(f"\n{name}:")
                        print(f"  Return: {result.get('total_return_pct', 0):.2f}%")
                        print(f"  Max DD: {result.get('max_drawdown_pct', 0):.2f}%")
                        print(f"  Sharpe: {result.get('sharpe_ratio', 0):.3f}")
                        
        except Exception as e:
            print(f"❌ Failed to load results: {e}")
        
        self.pause()

    def get_available_trading_accounts(self):
        """Get accounts that can be used for trading"""
        try:
            payload = {"onlyActiveAccounts": False}
            response = self.api.make_authenticated_request('POST', '/api/Account/search', json=payload)
            
            if response.status_code == 200:
                response_data = response.json()
                
                # The actual account data is in the response_data dictionary
                if isinstance(response_data, list):
                    accounts = response_data
                elif isinstance(response_data, dict):
                    # Try different possible keys for account data
                    accounts = (response_data.get('data') or 
                              response_data.get('accounts') or 
                              response_data.get('result') or [])
                else:
                    accounts = []
                
                # Filter for accounts that can trade and are visible
                trading_accounts = [
                    acc for acc in accounts 
                    if acc.get('canTrade', False) and acc.get('isVisible', False)
                ]
                return trading_accounts
            else:
                print(f"❌ API request failed with status {response.status_code}")
                return []
        except Exception as e:
            print(f"❌ Error fetching accounts: {e}")
            return []

    def select_trading_account(self):
        """Let user select a trading account"""
        print("📊 Fetching available trading accounts...")
        accounts = self.get_available_trading_accounts()
        
        if not accounts:
            print("❌ No trading accounts available")
            print("💡 Make sure you have active accounts with trading permissions")
            return None
        
        print(f"\n📋 Available Trading Accounts ({len(accounts)} found):")
        print("-" * 60)
        
        for i, account in enumerate(accounts, 1):
            account_type = "SIM" if account.get('simulated', True) else "LIVE"
            balance = account.get('balance', 0)
            print(f"  {i}. {account['name']} (ID: {account['id']})")
            print(f"     💰 Balance: ${balance:,.2f} | 🏷️  Type: {account_type}")
            print()
        
        while True:
            try:
                choice = input(f"👉 Select account (1-{len(accounts)}) or 0 to cancel: ").strip()
                
                if choice == '0':
                    return None
                
                choice_num = int(choice)
                if 1 <= choice_num <= len(accounts):
                    selected_account = accounts[choice_num - 1]
                    print(f"✅ Selected: {selected_account['name']} (${selected_account['balance']:,.2f})")
                    return selected_account
                else:
                    print(f"❌ Please enter a number between 1 and {len(accounts)}")
            except ValueError:
                print("❌ Please enter a valid number")

    def automation_menu(self):
        """Trade automation menu"""
        # Check if automation is available
        try:
            from .automation.trade_automation import TradeAutomation, AutomationConfig
            from .automation.risk_manager import RiskLimits
            AUTOMATION_AVAILABLE = True
        except ImportError:
            print("❌ Trade automation framework not available")
            print("📦 Install required dependencies or check installation")
            self.pause()
            return
            
        if not self.api.is_authenticated():
            print("❌ Please login first to access trade automation features")
            self.pause()
            return
            
        while True:
            self.clear_screen()
            self.print_header()

            options = [
                "🚀 Start RSI Automation (Paper Trading)",
                "📊 View Automation Status",
                "⚙️  Create Custom RSI Configuration", 
                "🧪 Test RSI Strategy with Simulation",
                "📂 Load Configuration from File",
                "💾 Export Sample Configuration",
                "🛡️  Configure Risk Limits",
                "⏹️  Stop Running Automation",
                "🚨 Emergency Stop (Close All Positions)"
            ]
            
            self.print_menu("TRADE AUTOMATION", options)
            choice = self.get_user_choice(len(options) + 1)
            
            if choice == 0:
                return
            elif choice == 1:
                self.start_rsi_automation()
            elif choice == 2:
                self.view_automation_status()
            elif choice == 3:
                self.create_custom_rsi_config()
            elif choice == 4:
                self.test_rsi_simulation()
            elif choice == 5:
                self.load_automation_config()
            elif choice == 6:
                self.export_sample_config()
            elif choice == 7:
                self.configure_risk_limits()
            elif choice == 8:
                self.stop_automation()
            elif choice == 9:
                self.emergency_stop_automation()
            elif choice == len(options) + 1:
                return

    def start_rsi_automation(self):
        """Start RSI automation with interactive setup"""
        print("🚀 Start RSI Automation")
        print("-" * 40)
        
        try:
            from .automation.trade_automation import TradeAutomation, AutomationConfig
            
            print("⚠️  IMPORTANT: This will start with PAPER TRADING mode for safety")
            print()
            
            # Step 1: Select trading account
            print("� Step 1: Select Trading Account")
            selected_account = self.select_trading_account()
            if not selected_account:
                print("❌ Account selection cancelled")
                self.pause()
                return
            
            account_id = selected_account['id']
            account_name = selected_account['name']
            account_balance = selected_account['balance']
            
            print(f"\n✅ Using Account: {account_name} (${account_balance:,.2f})")
            print()
            
            # Step 2: Configure strategy parameters
            print("🔧 Step 2: Configure RSI Strategy Parameters")
            print()
            
            # Get parameters from user
            symbol = input("📈 Trading Symbol [CON.F.US.MNQ.U25]: ").strip() or "CON.F.US.MNQ.U25"
            
            try:
                rsi_period = int(input("📊 RSI Period [14]: ") or "14")
                rsi_oversold = int(input("📉 RSI Oversold Level [30]: ") or "30") 
                rsi_overbought = int(input("📈 RSI Overbought Level [70]: ") or "70")
                risk_per_trade = float(input("💰 Risk per Trade (0.01 = 1%) [0.01]: ") or "0.01")
                max_trades_per_day = int(input("🔢 Max Trades per Day [3]: ") or "3")
            except ValueError:
                print("❌ Invalid input. Using default values.")
                rsi_period, rsi_oversold, rsi_overbought = 14, 30, 70
                risk_per_trade, max_trades_per_day = 0.01, 3
            
            # Create configuration with account
            config = AutomationConfig(
                strategy_name="RSI",
                strategy_params={
                    'rsi_period': rsi_period,
                    'rsi_oversold': rsi_oversold,
                    'rsi_overbought': rsi_overbought,
                    'risk_per_trade': risk_per_trade,
                    'max_trades_per_day': max_trades_per_day
                },
                symbols=[symbol],
                paper_trading=True,  # Always start with paper trading
                initial_capital=account_balance,
                account_id=account_id  # Add account ID to config
            )
            
            print(f"\n📋 Configuration Summary:")
            print(f"   Account: {account_name} (ID: {account_id})")
            print(f"   Balance: ${account_balance:,.2f}")
            print(f"   Symbol: {symbol}")
            print(f"   RSI Period: {rsi_period}")
            print(f"   Oversold/Overbought: {rsi_oversold}/{rsi_overbought}")
            print(f"   Risk per Trade: {risk_per_trade*100}%")
            print(f"   Max Trades/Day: {max_trades_per_day}")
            print(f"   Mode: PAPER TRADING")
            
            confirm = input("\n✅ Start automation with these settings? (y/N): ").lower()
            if confirm != 'y':
                print("❌ Automation start cancelled")
                self.pause()
                return
            
            # Create and start automation
            automation = TradeAutomation(self.api, config)
            
            print("\n🚀 Starting automation...")
            if automation.start_automation():
                print("✅ Automation started successfully!")
                print("📊 Monitoring for 2 minutes...")
                
                try:
                    automation.monitor_status(duration_minutes=2, check_interval=30)
                except KeyboardInterrupt:
                    print("\n⏹️  Monitoring stopped by user")
                
                print("\n📖 Automation is running in the background")
                print("💡 Use 'View Automation Status' to monitor performance")
                print("💡 Use 'Stop Running Automation' to stop safely")
            else:
                print("❌ Failed to start automation")
                
        except Exception as e:
            print(f"❌ Error starting automation: {e}")
        
        self.pause()

    def view_automation_status(self):
        """View current automation status"""
        print("📊 Automation Status")
        print("-" * 40)
        
        # This is a placeholder - in a real implementation, you'd need
        # to maintain automation session state
        print("ℹ️  Status checking requires persistent automation session")
        print("📝 Note: This is a demonstration interface")
        print("🔧 For full automation control, use the CLI commands:")
        print("   ./topstep-cli automation status")
        print("   ./topstep-cli automation monitor")
        
        self.pause()

    def create_custom_rsi_config(self):
        """Create and save custom RSI configuration"""
        print("⚙️  Create Custom RSI Configuration")
        print("-" * 40)
        
        try:
            from .automation.trade_automation import AutomationConfig
            
            # Get advanced parameters
            print("🔧 Advanced RSI Strategy Configuration:")
            
            symbol = input("📈 Trading Symbol [CON.F.US.MNQ.U25]: ").strip() or "CON.F.US.MNQ.U25"
            
            try:
                rsi_period = int(input("📊 RSI Period [14]: ") or "14")
                sma_period = int(input("📈 SMA Filter Period [20]: ") or "20")
                atr_period = int(input("📉 ATR Period [14]: ") or "14")
                rsi_oversold = int(input("📉 RSI Oversold [30]: ") or "30")
                rsi_overbought = int(input("📈 RSI Overbought [70]: ") or "70")
                risk_per_trade = float(input("💰 Risk per Trade [0.01]: ") or "0.01")
                stop_atr_mult = float(input("🛑 Stop Loss ATR Multiplier [1.0]: ") or "1.0")
                target_atr_mult = float(input("🎯 Take Profit ATR Multiplier [2.0]: ") or "2.0")
                max_trades = int(input("🔢 Max Trades per Day [3]: ") or "3")
            except ValueError:
                print("❌ Invalid input. Using defaults.")
                rsi_period, sma_period, atr_period = 14, 20, 14
                rsi_oversold, rsi_overbought = 30, 70
                risk_per_trade = 0.01
                stop_atr_mult, target_atr_mult = 1.0, 2.0
                max_trades = 3
            
            # Create configuration
            config = AutomationConfig(
                strategy_name="RSI",
                strategy_params={
                    'rsi_period': rsi_period,
                    'sma_period': sma_period,
                    'atr_period': atr_period,
                    'rsi_oversold': rsi_oversold,
                    'rsi_overbought': rsi_overbought,
                    'risk_per_trade': risk_per_trade,
                    'stop_atr_multiplier': stop_atr_mult,
                    'target_atr_multiplier': target_atr_mult,
                    'max_trades_per_day': max_trades
                },
                symbols=[symbol],
                paper_trading=True
            )
            
            # Save configuration
            config_dir = Path.home() / ".topstep-cli" / "automation"
            config_dir.mkdir(parents=True, exist_ok=True)
            
            filename = input(f"\n💾 Save as [custom_rsi_config.json]: ").strip() or "custom_rsi_config.json"
            if not filename.endswith('.json'):
                filename += '.json'
            
            filepath = config_dir / filename
            
            automation = TradeAutomation(self.api, config)
            automation.save_config_to_file(str(filepath))
            
            print(f"✅ Configuration saved to: {filepath}")
            print(f"🚀 To use: ./topstep-cli automation start -c {filepath}")
            
        except Exception as e:
            print(f"❌ Error creating configuration: {e}")
        
        self.pause()

    def test_rsi_simulation(self):
        """Test RSI strategy with simulated data"""
        print("🧪 Test RSI Strategy Simulation")
        print("-" * 40)
        
        print("ℹ️  This feature requires the full automation system")
        print("🔧 Use CLI command for testing:")
        print("   ./topstep-cli automation test-rsi --symbol CON.F.US.MNQ.U25 --duration 5")
        print()
        print("📖 The test will:")
        print("   • Use historical data for simulation")
        print("   • Run at accelerated speed")
        print("   • Show real-time performance metrics")
        print("   • Generate final results report")
        
        self.pause()

    def load_automation_config(self):
        """Load automation configuration from file"""
        print("📂 Load Configuration File")
        print("-" * 40)
        
        config_dir = Path.home() / ".topstep-cli" / "automation"
        
        if config_dir.exists():
            config_files = list(config_dir.glob("*.json"))
            if config_files:
                print("📁 Available configuration files:")
                for i, filepath in enumerate(config_files, 1):
                    print(f"   {i}. {filepath.name}")
                print()
                
                try:
                    choice = int(input("Choose file (number): "))
                    if 1 <= choice <= len(config_files):
                        selected_file = config_files[choice - 1]
                        print(f"📄 Selected: {selected_file}")
                        print(f"🚀 To use: ./topstep-cli automation start -c {selected_file}")
                    else:
                        print("❌ Invalid choice")
                except ValueError:
                    print("❌ Invalid input")
            else:
                print("📭 No configuration files found")
                print("💡 Create one using 'Create Custom RSI Configuration'")
        else:
            print("📭 Configuration directory doesn't exist")
            print("💡 Create configurations first")
        
        self.pause()

    def export_sample_config(self):
        """Export sample configuration file"""
        print("💾 Export Sample Configuration")
        print("-" * 40)
        
        print("🔧 Use CLI command to export sample:")
        print("   ./topstep-cli automation export-sample-config")
        print()
        print("📖 This creates a comprehensive configuration file with:")
        print("   • Complete RSI strategy parameters")
        print("   • Risk management settings")
        print("   • Trading time limits")
        print("   • Position size controls")
        
        self.pause()

    def configure_risk_limits(self):
        """Configure risk management limits"""
        print("🛡️  Configure Risk Limits")
        print("-" * 40)
        
        print("⚠️  Risk management is critical for automated trading")
        print()
        print("🔧 Key risk settings include:")
        print("   • Daily loss limits")
        print("   • Maximum position sizes")
        print("   • Drawdown thresholds")
        print("   • Trading time windows")
        print("   • Emergency stop conditions")
        print()
        print("📝 Edit risk limits in configuration files or use:")
        print("   ./topstep-cli automation create-configs")
        
        self.pause()

    def stop_automation(self):
        """Stop running automation"""
        print("⏹️  Stop Automation")
        print("-" * 40)
        
        print("⚠️  This requires an active automation session")
        print("🔧 Use CLI command to stop:")
        print("   ./topstep-cli automation stop")
        print()
        print("📖 This will:")
        print("   • Stop placing new orders")
        print("   • Close existing positions safely")
        print("   • Generate session summary")
        
        self.pause()

    def emergency_stop_automation(self):
        """Emergency stop - immediate position closure"""
        print("🚨 Emergency Stop")
        print("-" * 40)
        
        print("⚠️  EMERGENCY STOP - Use only in critical situations")
        print("🔧 Use CLI command for emergency stop:")
        print("   ./topstep-cli automation emergency-stop")
        print()
        print("📖 Emergency stop will:")
        print("   • Immediately close ALL positions")
        print("   • Cancel ALL pending orders")
        print("   • Block new trade entries")
        print("   • Generate emergency report")
        print()
        print("🚨 Only use when:")
        print("   • Market conditions are extreme")
        print("   • System is malfunctioning")
        print("   • Risk limits are breached")
        
        self.pause()


def main():
    """Main entry point"""
    try:
        cli = InteractiveTopstepCLI()
        cli.main_menu()
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ An error occurred: {e}")
        print("Please check your setup and try again.")


if __name__ == '__main__':
    main()
