# Topstep API CLI - Troubleshooting Guide

## Installation Issues

### Python Version
- **Error**: `python3: command not found`
- **Solution**: Install Python 3.7 or later from [python.org](https://python.org)

### Permission Issues
- **Error**: `Permission denied`
- **Solution**: Make scripts executable: `chmod +x *.sh topstep_cli.py`

### Virtual Environment Issues
- **Error**: `venv: command not found`
- **Solution**: Use `python3 -m venv venv` instead

## Authentication Issues

### Invalid Credentials
- **Error**: `Login failed: PasswordVerificationFailed`
- **Solution**: 
  1. Verify username and password
  2. Check if account is active
  3. Try API key authentication instead

### Token Expiration
- **Error**: `Session validation failed: ExpiredToken`
- **Solution**: 
  ```bash
  python3 topstep_cli.py auth logout
  python3 topstep_cli.py auth login
  ```

### Missing Required Fields
- **Error**: Login requires device ID, app ID, verify key
- **Solution**: 
  1. Get these values from Topstep support
  2. Or use API key authentication: `python3 topstep_cli.py auth login-key`

## API Connection Issues

### Connection Timeout
- **Error**: `Failed to reach API: Connection timeout`
- **Solution**:
  1. Check internet connection
  2. Verify API endpoint: `python3 topstep_cli.py ping`
  3. Check firewall settings

### SSL Certificate Issues
- **Error**: `SSL certificate verification failed`
- **Solution**: Update certificates or use `--verify=false` (not recommended for production)

## Command Execution Issues

### Account Not Found
- **Error**: `AccountNotFound`
- **Solution**: 
  1. Run `python3 topstep_cli.py account search` to get valid account IDs
  2. Use the correct account ID in subsequent commands

### Contract Not Found
- **Error**: `ContractNotFound`
- **Solution**:
  1. Run `python3 topstep_cli.py contract search` to find available contracts
  2. Use exact contract ID format (e.g., "ESZ23", not "ES")

### Insufficient Permissions
- **Error**: `OrderRejected` or `AccountRejected`
- **Solution**: Contact Topstep support to verify account permissions

## Data Format Issues

### Invalid Date Format
- **Error**: Date parsing error
- **Solution**: Use ISO format: `2024-01-01T00:00:00`

### Invalid Parameters
- **Error**: Order type validation failed
- **Solution**: Use exact values:
  - Order types: `Market`, `Limit`, `Stop`, `StopLimit`, `TrailingStop`
  - Sides: `Bid` (buy), `Ask` (sell)

## Output Issues

### Missing Data in Tables
- **Issue**: Tables show empty or missing columns
- **Solution**: 
  1. Use `--format json` to see raw data
  2. Check if API returned empty results
  3. Verify search parameters

### Encoding Issues
- **Issue**: Special characters not displaying correctly
- **Solution**: Set terminal encoding to UTF-8

## Performance Issues

### Slow Response Times
- **Issue**: Commands take too long
- **Solution**:
  1. Reduce date ranges for historical data
  2. Use smaller limits for large datasets
  3. Check network connection

### Memory Usage
- **Issue**: High memory usage with large datasets
- **Solution**: Use pagination or smaller date ranges

## Common Error Codes

| Error Code | Description | Solution |
|------------|-------------|----------|
| 0 | Success | No action needed |
| 1 | UserNotFound | Check username |
| 2 | PasswordVerificationFailed | Check password |
| 3 | InvalidCredentials | Re-enter credentials |
| 4 | AppNotFound | Check app ID |
| 5 | AppVerificationFailed | Check verify key |
| 6 | InvalidDevice | Check device ID |
| 7 | AgreementsNotSigned | Sign required agreements |
| 8 | UnknownError | Contact support |

## Debug Mode

Enable verbose logging:
```bash
python3 topstep_cli.py --verbose COMMAND
```

## Getting Help

### Command Help
```bash
python3 topstep_cli.py --help
python3 topstep_cli.py COMMAND --help
python3 topstep_cli.py COMMAND SUBCOMMAND --help
```

### Check Configuration
```bash
python3 topstep_cli.py auth status
cat ~/.topstep-cli/token.json  # If exists
```

### Test Individual Components
```bash
# Test API connectivity
python3 topstep_cli.py ping

# Test authentication
python3 topstep_cli.py auth validate

# Test basic functionality
python3 topstep_cli.py contract search --live
```

## Support Resources

1. **Topstep API Documentation**: Check official API docs
2. **Support Contact**: Contact Topstep technical support
3. **CLI Issues**: Check GitHub issues or create new one
4. **Configuration**: Review `config.example.json` for reference

## Reset Everything

If all else fails, reset the CLI:
```bash
# Remove virtual environment
rm -rf venv

# Remove stored tokens
rm -rf ~/.topstep-cli

# Re-run setup
./setup.sh
```
