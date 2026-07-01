#!/usr/bin/env python3
"""
cli.py
------
Command-line entry point for the Simplified Trading Bot (Binance Futures
Testnet, USDT-M).

Examples
--------
Market order:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

Limit order:
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 65000

Stop-limit order (bonus):
    python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.01 \\
        --price 60500 --stop-price 60000
"""

import argparse
import os
import sys

from dotenv import load_dotenv
from binance.exceptions import BinanceAPIException, BinanceRequestException

from bot.client import BinanceFuturesTestnetClient
from bot.logging_config import setup_logger
from bot.orders import OrderManager
from bot.validators import (
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_symbol,
)

load_dotenv()  # Load BINANCE_API_KEY / BINANCE_API_SECRET from .env if present
logger = setup_logger()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Place MARKET / LIMIT / STOP_LIMIT orders on Binance Futures Testnet.",
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL", "buy", "sell"],
                         help="Order side")
    parser.add_argument("--type", required=True, dest="order_type",
                         choices=["MARKET", "LIMIT", "STOP_LIMIT", "market", "limit", "stop_limit"],
                         help="Order type")
    parser.add_argument("--quantity", required=True, type=float, help="Order quantity")
    parser.add_argument("--price", type=float, default=None,
                         help="Limit price (required for LIMIT / STOP_LIMIT)")
    parser.add_argument("--stop-price", type=float, default=None,
                         help="Stop trigger price (required for STOP_LIMIT)")
    parser.add_argument("--time-in-force", default="GTC", choices=["GTC", "IOC", "FOK"],
                         help="Time in force for LIMIT/STOP_LIMIT orders (default: GTC)")
    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    # ---- 1. Validate input ----
    try:
        symbol = validate_symbol(args.symbol)
        side = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity = validate_quantity(args.quantity)
        price = validate_price(args.price, order_type, args.stop_price)
    except ValueError as exc:
        logger.error("Input validation failed: %s", exc)
        print(f"[FAILED] Invalid input: {exc}")
        return 1

    # ---- 2. Print order request summary ----
    print("=" * 60)
    print("ORDER REQUEST SUMMARY")
    print("=" * 60)
    print(f"  Symbol       : {symbol}")
    print(f"  Side         : {side}")
    print(f"  Type         : {order_type}")
    print(f"  Quantity     : {quantity}")
    if order_type in ("LIMIT", "STOP_LIMIT"):
        print(f"  Price        : {price}")
        print(f"  TimeInForce  : {args.time_in_force}")
    if order_type == "STOP_LIMIT":
        print(f"  Stop Price   : {args.stop_price}")
    print("=" * 60)

    # ---- 3. Load credentials ----
    api_key = os.environ.get("BINANCE_API_KEY")
    api_secret = os.environ.get("BINANCE_API_SECRET")

    try:
        client = BinanceFuturesTestnetClient(api_key, api_secret)
    except (ValueError, ConnectionError) as exc:
        logger.error("Client initialization failed: %s", exc)
        print(f"[FAILED] {exc}")
        return 1

    order_manager = OrderManager(client)

    # ---- 4. Place the order ----
    try:
        if order_type == "MARKET":
            response = order_manager.place_market_order(symbol, side, quantity)
        elif order_type == "LIMIT":
            response = order_manager.place_limit_order(
                symbol, side, quantity, price, time_in_force=args.time_in_force
            )
        else:  # STOP_LIMIT
            response = order_manager.place_stop_limit_order(
                symbol, side, quantity, price, args.stop_price,
                time_in_force=args.time_in_force,
            )
    except (BinanceAPIException, BinanceRequestException) as exc:
        print(f"[FAILED] Binance API error: {exc}")
        return 1
    except Exception as exc:  # noqa: BLE001 - network errors, etc.
        logger.error("Unexpected error placing order: %s", exc)
        print(f"[FAILED] Unexpected error: {exc}")
        return 1

    # ---- 5. Print order response details ----
    print("ORDER RESPONSE")
    print("=" * 60)
    print(f"  {OrderManager.summarize_response(response)}")
    print("=" * 60)
    print("[SUCCESS] Order placed successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
