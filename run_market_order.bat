@echo off
cd trading_bot
echo Running MARKET order: BTCUSDT BUY 0.01
venv\Scripts\python.exe cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
pause
