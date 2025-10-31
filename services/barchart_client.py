
import os
import datetime as dt
from typing import List, Optional, Dict, Any
import pandas as pd

try:
    from barchart import OnDemandClient  # type: ignore
except Exception:
    OnDemandClient = None  # allow import even if not installed

class BarchartService:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("BARCHART_API_KEY")
        self.enabled = bool(self.api_key and OnDemandClient is not None)
        self._client = OnDemandClient(api_key=self.api_key) if self.enabled else None

    def ensure_enabled(self):
        if not self.enabled:
            raise RuntimeError("Barchart not enabled (missing API key or package).")

    def get_quote(self, symbols: List[str]) -> pd.DataFrame:
        self.ensure_enabled()
        data = self._client.get_quote(symbols=",".join(symbols))
        return pd.DataFrame(data)

    def get_history(self, symbol: str, start: dt.date, end: dt.date) -> pd.DataFrame:
        self.ensure_enabled()
        # Barchart expects strings in YYYY-MM-DD
        res = self._client.get_history(
            symbol=symbol,
            type="daily",
            startDate=start.strftime("%Y-%m-%d"),
            endDate=end.strftime("%Y-%m-%d"),
        )
        df = pd.DataFrame(res)
        # Normalize common column names
        rename = {
            "tradingDay": "date",
            "open": "open",
            "high": "high",
            "low": "low",
            "close": "close",
            "volume": "volume",
        }
        df = df.rename(columns=rename)
        df["date"] = pd.to_datetime(df["date"]).dt.date
        return df.sort_values("date").reset_index(drop=True)

# ---- Demo Mode generator ----
def demo_history(symbol: str, start: dt.date, end: dt.date, seed: int = 42) -> pd.DataFrame:
    rng = pd.date_range(start, end, freq="B")
    rs = pd.Series(range(len(rng)))
    np = __import__("numpy")
    np.random.seed(abs(hash(symbol)) % (2**32))
    prices = 100 + np.cumsum(np.random.normal(0, 1.2, size=len(rng)))
    highs = prices + np.abs(np.random.normal(0.2, 0.6, size=len(rng)))
    lows = prices - np.abs(np.random.normal(0.2, 0.6, size=len(rng)))
    opens = prices + np.random.normal(0, 0.3, size=len(rng))
    volume = np.random.randint(1e6, 5e6, size=len(rng))
    df = pd.DataFrame({
        "date": rng.date,
        "open": opens,
        "high": highs,
        "low": lows,
        "close": prices,
        "volume": volume
    })
    return df

def get_history(symbol: str, start: dt.date, end: dt.date) -> pd.DataFrame:
    """Facade: tries Barchart, falls back to demo data"""
    svc = BarchartService()
    if svc.enabled:
        try:
            return svc.get_history(symbol, start, end)
        except Exception as e:
            # Fallback to demo if API error
            return demo_history(symbol, start, end)
    else:
        return demo_history(symbol, start, end)
