import yfinance as yf
from datetime import datetime, timezone
import pandas as pd

try:
    # Test 1m
    msft = yf.Ticker("MSFT")
    hist = msft.history(start="2024-01-12", end="2024-01-16", interval="1m")
    if not hist.empty:
        print("1m data index type:", type(hist.index[0]))
        print("1m data index sample:", hist.index[0])
    
    # Test 1d mutual fund
    vfiax = yf.Ticker("VFIAX")
    hist2 = vfiax.history(start="2024-01-12", end="2024-01-16", interval="1d")
    if not hist2.empty:
        print("1d data index type:", type(hist2.index[0]))
        print("1d data index sample:", hist2.index[0])
except Exception as e:
    print("Error:", e)
