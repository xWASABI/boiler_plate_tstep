# 🚀 Quick Start Guide - Topstep API CLI

## 1. 📦 **Setup (One Time)**
```bash
# Make setup script executable and run it
chmod +x setup.sh
./setup.sh
```

## 2. 🎯 **Choose Your Style**

### 📱 **Easy Mode - Interactive Menus**
```bash
# See what it's about
./demo.sh

# Start the interactive CLI
./topstep-interactive
```

**Then follow the menus:**
1. Type `1` → Authentication
2. Type `1` → Login with Username/Password
3. Enter your credentials when prompted
4. Navigate menus by typing numbers!

### 🖥️ **Advanced Mode - Command Line**
```bash
# Activate environment
source venv/bin/activate

# Login
python3 topstep_cli.py auth login

# Use commands
python3 topstep_cli.py account search
python3 topstep_cli.py contract search
```

## 3. 📋 **Typical Workflow**

### Interactive Mode:
```
./topstep-interactive
→ 1 (Authentication)
→ 1 (Login)
→ [Enter credentials]
→ 0 (Back to main)
→ 2 (Account Management)
→ 1 (Search Accounts)
→ [Note your account ID]
→ 0 (Back to main)
→ 4 (Order Management)
→ 2 (View Open Orders)
→ [Enter account ID]
```

### Command Mode:
```bash
python3 topstep_cli.py auth login
python3 topstep_cli.py account search
python3 topstep_cli.py order open --account-id YOUR_ID
```

## 4. 🎯 **Key Information You'll Need**

After authentication, collect these:
- **Account ID** (from Account Management)
- **Contract IDs** (from Contract Management, e.g., "ESZ23")

Use these for:
- Placing orders
- Viewing positions
- Getting historical data
- Managing trades

## 5. 🔧 **Troubleshooting**

### If something doesn't work:
1. **Check setup**: `./quickstart.sh`
2. **Test connection**: `python3 topstep_cli.py ping`
3. **Check auth**: `python3 topstep_cli.py auth status`
4. **Re-login if needed**: `python3 topstep_cli.py auth logout && python3 topstep_cli.py auth login`

### Common issues:
- **"Not authenticated"** → Run authentication first
- **"Account not found"** → Get account ID from account search
- **"Contract not found"** → Use exact contract format from contract search

## 6. 🎉 **You're Ready!**

Start with:
```bash
./topstep-interactive
```

The interactive mode will guide you through everything step by step! 🚀
