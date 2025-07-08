from kiteconnect import KiteConnect
from dotenv import load_dotenv
import os

load_dotenv()

# Initialize Kite
kite = KiteConnect(api_key=os.getenv("API_KEY"))
print(kite.login_url())
print("Open the link in the browser and get the request token from the redirected url")
token = input("Enter the request token: ")
data = kite.generate_session(token, api_secret=os.getenv("API_SECRET"))
kite.set_access_token(data["access_token"])
print("✅ Kite session created")

# 📈 Place Trade Function
def place_trade(stock_symbol: str, side: str, at_price: float, stop_loss: float, quantity: int, kite):
    """
    Places a real-time trade using Kite Connect API.

    Args:
        stock_symbol (str): Symbol (e.g., 'VEDL')
        side (str): 'buy' or 'sell'
        at_price (float): The limit price to place the order
        stop_loss (float): Stop loss price
        quantity (int): Number of shares
    """
    # NSE token fetch (one-time for static trading list)
    instruments = kite.instruments("NSE")
    token = next((i["instrument_token"] for i in instruments if i["tradingsymbol"] == stock_symbol), None)
    if not token:
        raise ValueError(f"Symbol {stock_symbol} not found in NSE instruments.")

    transaction_type = kite.TRANSACTION_TYPE_BUY if side.lower() == "buy" else kite.TRANSACTION_TYPE_SELL

    try:
        order_id = kite.place_order(
            variety=kite.VARIETY_REGULAR,
            exchange=kite.EXCHANGE_NSE,
            tradingsymbol=stock_symbol,
            transaction_type=transaction_type,
            quantity=quantity,
            product=kite.PRODUCT_MIS,  # Use CNC for delivery
            order_type=kite.ORDER_TYPE_LIMIT,
            price=at_price,
            trigger_price=stop_loss,
            validity=kite.VALIDITY_DAY
        )
        print(f"✅ Order placed successfully: ID {order_id}")
        return order_id

    except Exception as e:
        print(f"❌ Error placing order for {stock_symbol}: {e}")
        return None
