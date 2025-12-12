from flask import Flask, request, jsonify
import time
import uuid

app = Flask(__name__)
orders_db = {}

@app.route("/fapi/v1/order", methods=["POST"])
def place_order():
    data = request.args.to_dict()
    symbol = data.get("symbol")
    side = data.get("side")
    qty = float(data.get("quantity", 0))
    otype = data.get("type")
    price = data.get("price")
    stop = data.get("stopPrice")

    order_id = str(uuid.uuid4())[:8]
    ts = int(time.time() * 1000)

    order = {
        "orderId": order_id,
        "symbol": symbol,
        "side": side,
        "type": otype,
        "origQty": qty,
        "executedQty": 0,
        "status": "NEW",
        "price": price,
        "stopPrice": stop,
        "updateTime": ts
    }

    if otype == "MARKET":
        order["status"] = "FILLED"
        order["executedQty"] = qty

    orders_db[order_id] = order
    return jsonify(order)

@app.route("/fapi/v1/order", methods=["GET"])
def get_order():
    oid = request.args.get("orderId")
    if oid in orders_db:
        return jsonify(orders_db[oid])
    return jsonify({"msg": "Order not found"}), 404

@app.route("/fapi/v1/order", methods=["DELETE"])
def cancel_order():
    oid = request.args.get("orderId")
    if oid in orders_db:
        orders_db[oid]["status"] = "CANCELED"
        return jsonify({"msg": "Canceled", "orderId": oid})
    return jsonify({"msg": "Order not found"}), 404

if __name__ == "__main__":
    print("Fake Exchange running at http://localhost:5001")
    app.run(port=5001)
