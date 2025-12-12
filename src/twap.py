
import time
import logging
from orders import Orders

logger = logging.getLogger(__name__)

class TWAP:
    """
    Simple TWAP strategy: split quantity into n_slices and place market orders at fixed intervals.
    Not super advanced — good for assignment/demo.
    """
    def __init__(self, orders: Orders, symbol, side, total_qty, duration_s=60, slices=6, interval=None):
        self.orders = orders
        self.symbol = symbol
        self.side = side
        self.total_qty = float(total_qty)
        self.slices = int(slices)
        self.duration_s = duration_s
        self.interval = interval or (duration_s / slices)

    def run(self):
        qty_per_slice = round(self.total_qty / self.slices, 6)
        results = []
        logger.info("TWAP starting: %s slices=%d interval=%.1f qty/slice=%s",
                    self.symbol, self.slices, self.interval, qty_per_slice)
        for i in range(self.slices):
            logger.info("TWAP slice %d/%d placing market order qty=%s", i+1, self.slices, qty_per_slice)
            res = self.orders.place_market_order(self.symbol, self.side, qty_per_slice)
            results.append(res)
            if i < self.slices - 1:
                time.sleep(self.interval)
        logger.info("TWAP finished")
        return results
