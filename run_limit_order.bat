@echo off
cd trading_bot
echo Running LIMIT order: BTCUSDT SELL 0.01 at $65,000
venv\Scripts\python.exe cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 65000
pause
