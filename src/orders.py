import time
import logging
from client_wrapper import FuturesRestClient

logger = logging.getLogger(__name__)

class OrderError(Exception):
    pass

class Orders:
    def __init__(self, client: FuturesRestClient):
        self.client = client

    def place_market_order(self, symbol, side, quantity, reduceOnly=False, timeInForce=None):
        params = {
            "symbol": symbol,
            "side": side,
            "type": "MARKET",
            "quantity": quantity,
            "reduceOnly": str(reduceOnly).lower()
        }
        return self._execute_order(params)

    def place_limit_order(self, symbol, side, quantity, price, timeInForce="GTC", reduceOnly=False):
        params = {
            "symbol": symbol,
            "side": side,
            "type": "LIMIT",
            "timeInForce": timeInForce,
            "quantity": quantity,
            "price": price,
            "reduceOnly": str(reduceOnly).lower()
        }
        return self._execute_order(params)

    def place_stop_limit(self, symbol, side, quantity, stopPrice, price, timeInForce="GTC", reduceOnly=False):
        params = {
            "symbol": symbol,
            "side": side,
            "type": "STOP",
            "quantity": quantity,
            "stopPrice": stopPrice,
            "price": price,
            "timeInForce": timeInForce,
            "reduceOnly": str(reduceOnly).lower()
        }
        return self._execute_order(params)

    def _execute_order(self, params):
        path = "/fapi/v1/order"
        try:
            result = self.client.post(path, params=params)
            logger.info("Order placed: %s", result)
            return result
        except Exception as e:
            logger.exception("Failed to place order: %s", e)
            raise OrderError(str(e))

    def get_order(self, symbol, orderId=None, origClientOrderId=None):
        params = {"symbol": symbol}
        if orderId:
            params["orderId"] = orderId
        if origClientOrderId:
            params["origClientOrderId"] = origClientOrderId

        return self.client.get("/fapi/v1/order", params)

    def cancel_order(self, symbol, orderId=None, origClientOrderId=None):
        params = {"symbol": symbol}
        if orderId:
            params["orderId"] = orderId
        if origClientOrderId:
            params["origClientOrderId"] = origClientOrderId

        return self.client.delete("/fapi/v1/order", params)

    
    def place_simple_oco(self, symbol, side, quantity, tp_price, stop_price, stop_limit_price, poll_interval=2):
        logger.info("Placing OCO")

        opposite = "SELL" if side.upper() == "BUY" else "BUY"

        tp_order = self.place_limit_order(symbol, opposite, quantity, price=tp_price, reduceOnly=True)
        sl_order = self.place_stop_limit(symbol, opposite, quantity, stopPrice=stop_price, price=stop_limit_price, reduceOnly=True)

        tp_id = tp_order["orderId"]
        sl_id = sl_order["orderId"]

        while True:
            tp_status = self.get_order(symbol, orderId=tp_id)
            sl_status = self.get_order(symbol, orderId=sl_id)

            if tp_status["status"] == "FILLED":
                self.cancel_order(symbol, orderId=sl_id)
                break

            if sl_status["status"] == "FILLED":
                self.cancel_order(symbol, orderId=tp_id)
                break

            time.sleep(poll_interval)

        return {"tp": tp_order, "sl": sl_order}
