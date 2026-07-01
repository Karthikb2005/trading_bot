"""
orders.py
---------
Order placement logic. Builds the request payload for each supported order
type, sends it via the client layer, and normalizes the response for the
CLI layer to print.
"""

import logging

from bot.client import BinanceFuturesTestnetClient

logger = logging.getLogger("trading_bot")


class OrderManager:
    """
    Order-type-aware layer sitting between the CLI and the raw Binance client.
    """

    def __init__(self, client: BinanceFuturesTestnetClient):
        self.client = client

    def place_market_order(self, symbol: str, side: str, quantity: float) -> dict:
        params = {
            "symbol": symbol,
            "side": side,
            "type": "MARKET",
            "quantity": quantity,
        }
        logger.debug("Building MARKET order: %s", params)
        return self.client.create_order(**params)

    def place_limit_order(self, symbol: str, side: str, quantity: float, price: float,
                           time_in_force: str = "GTC") -> dict:
        params = {
            "symbol": symbol,
            "side": side,
            "type": "LIMIT",
            "quantity": quantity,
            "price": price,
            "timeInForce": time_in_force,
        }
        logger.debug("Building LIMIT order: %s", params)
        return self.client.create_order(**params)

    def place_stop_limit_order(self, symbol: str, side: str, quantity: float,
                                price: float, stop_price: float,
                                time_in_force: str = "GTC") -> dict:
        """
        Bonus order type: STOP-LIMIT (a stop order that becomes a LIMIT
        order once the stop price is reached).
        """
        params = {
            "symbol": symbol,
            "side": side,
            "type": "STOP",
            "quantity": quantity,
            "price": price,
            "stopPrice": stop_price,
            "timeInForce": time_in_force,
        }
        logger.debug("Building STOP_LIMIT order: %s", params)
        return self.client.create_order(**params)

    @staticmethod
    def summarize_response(response: dict) -> str:
        """
        Extract the key fields the assignment asks us to display:
        orderId, status, executedQty, avgPrice (if available).
        """
        order_id = response.get("orderId", "N/A")
        status = response.get("status", "N/A")
        executed_qty = response.get("executedQty", "N/A")
        avg_price = response.get("avgPrice", "N/A")
        return (
            f"orderId={order_id} | status={status} | "
            f"executedQty={executed_qty} | avgPrice={avg_price}"
        )
