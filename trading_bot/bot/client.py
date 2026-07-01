"""
client.py
---------
Thin wrapper around python-binance's Client, pinned to the Binance Futures
Testnet (USDT-M). Keeps all raw API interaction in one place so the rest of
the app (orders.py, cli.py) never talks to python-binance directly.
"""

import logging

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException

logger = logging.getLogger("trading_bot")

FUTURES_TESTNET_BASE_URL = "https://testnet.binancefuture.com"


class BinanceFuturesTestnetClient:
    """
    Wraps python-binance's Client configured for Binance Futures Testnet.
    """

    def __init__(self, api_key: str, api_secret: str):
        if not api_key or not api_secret:
            raise ValueError(
                "API key/secret missing. Set BINANCE_API_KEY and BINANCE_API_SECRET "
                "(env vars or .env file)."
            )

        logger.debug("Initializing Binance client against Futures Testnet.")
        try:
            self._client = Client(api_key, api_secret, testnet=True)
        except (BinanceAPIException, BinanceRequestException) as exc:
            logger.error("Failed to initialize Binance client: %s", exc)
            raise ConnectionError(
                f"Could not reach Binance Testnet during client initialization: {exc}"
            ) from exc

        # Belt-and-braces: explicitly point the futures endpoints at testnet,
        # in case the installed python-binance version doesn't do this
        # automatically for testnet=True.
        self._client.FUTURES_URL = FUTURES_TESTNET_BASE_URL + "/fapi"

    def ping(self):
        """Basic connectivity check to the Futures Testnet."""
        logger.debug("Pinging Binance Futures Testnet...")
        try:
            self._client.futures_ping()
            server_time = self._client.futures_time()
            logger.info("Connected to Binance Futures Testnet. Server time: %s", server_time)
            return server_time
        except (BinanceAPIException, BinanceRequestException) as exc:
            logger.error("Connectivity check failed: %s", exc)
            raise

    def create_order(self, **params):
        """
        Place a futures order. `params` are passed straight through to
        python-binance's futures_create_order (symbol, side, type, quantity,
        price, timeInForce, stopPrice, etc.)

        All requests and raw responses are logged for traceability.
        """
        logger.info("Submitting order request: %s", params)
        try:
            response = self._client.futures_create_order(**params)
            logger.info("Order response received: %s", response)
            return response
        except BinanceAPIException as exc:
            # Errors returned by Binance itself (bad symbol, insufficient margin, etc.)
            logger.error("Binance API error while placing order: %s", exc)
            raise
        except BinanceRequestException as exc:
            # Malformed request / network-level issue before reaching Binance
            logger.error("Binance request error while placing order: %s", exc)
            raise
        except Exception as exc:  # noqa: BLE001 - we want to log + re-raise anything unexpected
            logger.error("Unexpected error while placing order: %s", exc)
            raise

    def get_order_status(self, symbol: str, order_id: int):
        """Fetch the latest status of a previously placed order."""
        logger.debug("Fetching order status for symbol=%s order_id=%s", symbol, order_id)
        try:
            response = self._client.futures_get_order(symbol=symbol, orderId=order_id)
            logger.info("Order status response: %s", response)
            return response
        except (BinanceAPIException, BinanceRequestException) as exc:
            logger.error("Error fetching order status: %s", exc)
            raise
