"""
validators.py
-------------
Input validation for CLI arguments. Raises ValueError with a clear message
on any invalid input, so the CLI layer can catch and report it cleanly.
"""

import re

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_LIMIT"}

# Basic Binance Futures symbol pattern, e.g. BTCUSDT, ETHUSDT, 1000SHIBUSDT
_SYMBOL_RE = re.compile(r"^[A-Z0-9]{2,17}USDT$")


def validate_symbol(symbol: str) -> str:
    symbol = symbol.strip().upper()
    if not symbol:
        raise ValueError("Symbol cannot be empty.")
    if not _SYMBOL_RE.match(symbol):
        raise ValueError(
            f"Invalid symbol format: '{symbol}'. Expected a USDT-M pair like 'BTCUSDT'."
        )
    return symbol


def validate_side(side: str) -> str:
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValueError(f"Invalid side: '{side}'. Must be one of {sorted(VALID_SIDES)}.")
    return side


def validate_order_type(order_type: str) -> str:
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValueError(
            f"Invalid order type: '{order_type}'. Must be one of {sorted(VALID_ORDER_TYPES)}."
        )
    return order_type


def validate_quantity(quantity: float) -> float:
    try:
        quantity = float(quantity)
    except (TypeError, ValueError):
        raise ValueError(f"Quantity must be a number, got: '{quantity}'.")
    if quantity <= 0:
        raise ValueError(f"Quantity must be positive, got: {quantity}.")
    return quantity


def validate_price(price, order_type: str, stop_price=None):
    """
    Price is required for LIMIT and STOP_LIMIT orders, and must be > 0.
    Not required (and ignored) for MARKET orders.
    """
    if order_type == "MARKET":
        return None

    if price is None:
        raise ValueError(f"Price is required for {order_type} orders.")
    try:
        price = float(price)
    except (TypeError, ValueError):
        raise ValueError(f"Price must be a number, got: '{price}'.")
    if price <= 0:
        raise ValueError(f"Price must be positive, got: {price}.")

    if order_type == "STOP_LIMIT":
        if stop_price is None:
            raise ValueError("Stop price is required for STOP_LIMIT orders.")
        try:
            stop_price = float(stop_price)
        except (TypeError, ValueError):
            raise ValueError(f"Stop price must be a number, got: '{stop_price}'.")
        if stop_price <= 0:
            raise ValueError(f"Stop price must be positive, got: {stop_price}.")

    return price
