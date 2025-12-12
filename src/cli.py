import argparse
import logging
import sys
from client_wrapper import FuturesRestClient
from orders import Orders, OrderError
from twap import TWAP
from logging.handlers import RotatingFileHandler

logger = logging.getLogger()
logger.setLevel(logging.INFO)
formatter = logging.Formatter('%(asctime)s %(levelname)s: %(message)s')

fh = RotatingFileHandler("bot.log", maxBytes=5_000_000, backupCount=3)
fh.setFormatter(formatter)
logger.addHandler(fh)

sh = logging.StreamHandler(sys.stdout)
sh.setFormatter(formatter)
logger.addHandler(sh)

def validate_symbol(sym):
    return sym.upper()

def validate_side(s):
    s = s.upper()
    if s not in ("BUY", "SELL"):
        raise argparse.ArgumentTypeError("Side must be BUY or SELL")
    return s

def main():
    parser = argparse.ArgumentParser("Mock Binance Futures Bot")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_market = sub.add_parser("market")
    p_market.add_argument("symbol", type=validate_symbol)
    p_market.add_argument("side", type=validate_side)
    p_market.add_argument("quantity", type=float)

    p_limit = sub.add_parser("limit")
    p_limit.add_argument("symbol", type=validate_symbol)
    p_limit.add_argument("side", type=validate_side)
    p_limit.add_argument("quantity", type=float)
    p_limit.add_argument("price", type=float)

    p_stop = sub.add_parser("stop_limit")
    p_stop.add_argument("symbol")
    p_stop.add_argument("side", type=validate_side)
    p_stop.add_argument("quantity", type=float)
    p_stop.add_argument("stopPrice", type=float)
    p_stop.add_argument("price", type=float)

    p_oco = sub.add_parser("oco")
    p_oco.add_argument("symbol")
    p_oco.add_argument("side")
    p_oco.add_argument("quantity", type=float)
    p_oco.add_argument("tp_price", type=float)
    p_oco.add_argument("stop_price", type=float)
    p_oco.add_argument("stop_limit_price", type=float)

    p_twap = sub.add_parser("twap")
    p_twap.add_argument("symbol")
    p_twap.add_argument("side")
    p_twap.add_argument("total_qty", type=float)
    p_twap.add_argument("--duration", type=float, default=60)
    p_twap.add_argument("--slices", type=int, default=6)

    args = parser.parse_args()

    client = FuturesRestClient()
    orders = Orders(client)

    try:
        if args.cmd == "market":
            res = orders.place_market_order(args.symbol, args.side, args.quantity)
            print(res)

        elif args.cmd == "limit":
            res = orders.place_limit_order(args.symbol, args.side, args.quantity, args.price)
            print(res)

        elif args.cmd == "stop_limit":
            res = orders.place_stop_limit(args.symbol, args.side, args.quantity, args.stopPrice, args.price)
            print(res)

        elif args.cmd == "oco":
            res = orders.place_simple_oco(args.symbol, args.side, args.quantity, args.tp_price, args.stop_price, args.stop_limit_price)
            print(res)

        elif args.cmd == "twap":
            twap = TWAP(orders, args.symbol, args.side, args.total_qty, args.duration, args.slices)
            res = twap.run()
            print(res)

    except OrderError as oe:
        print("Order failed:", oe)

if __name__ == "__main__":
    main()
