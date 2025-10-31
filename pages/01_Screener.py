
import streamlit as st
import pandas as pd
import datetime as dt

from services.barchart_client import get_history
from analysis.indicators import sma, rsi

st.set_page_config(page_title="Screener", layout="wide")

st.sidebar.header("Screener Filters")
symbols_input = st.sidebar.text_area(
    "Symbols (comma-separated)",
    value="AAPL,MSFT,NVDA,GOOGL,AMZN,TSLA,META,AMD",
    help="Use ticker symbols separated by commas."
)
start = st.sidebar.date_input("Start Date", dt.date.today() - dt.timedelta(days=365))
end = st.sidebar.date_input("End Date", dt.date.today())

rsi_min, rsi_max = st.sidebar.slider("RSI (14) range", 0, 100, (30, 70))
sma_fast = st.sidebar.number_input("SMA Fast", min_value=5, max_value=200, value=20, step=1)
sma_slow = st.sidebar.number_input("SMA Slow", min_value=5, max_value=400, value=50, step=1)

run_btn = st.sidebar.button("Run Screener")

st.title("Screener")
st.caption("Filters applied to closing prices.")

if run_btn:
    symbols = [s.strip().upper() for s in symbols_input.split(",") if s.strip()]
    rows = []
    prog = st.progress(0.0, text="Fetching data...")
    for i, sym in enumerate(symbols, start=1):
        try:
            df = get_history(sym, start, end)
            if df.empty:
                continue
            df["SMA_fast"] = sma(df["close"], sma_fast)
            df["SMA_slow"] = sma(df["close"], sma_slow)
            df["RSI14"] = rsi(df["close"], 14)
            last = df.iloc[-1]

            cond_rsi = (last["RSI14"] >= rsi_min) and (last["RSI14"] <= rsi_max)
            cond_cross = last["SMA_fast"] > last["SMA_slow"]

            rows.append({
                "Symbol": sym,
                "Date": last["date"],
                "Close": round(float(last["close"]), 2),
                f"SMA{int(sma_fast)}": round(float(last["SMA_fast"]), 2) if pd.notna(last["SMA_fast"]) else None,
                f"SMA{int(sma_slow)}": round(float(last["SMA_slow"]), 2) if pd.notna(last["SMA_slow"]) else None,
                "RSI14": round(float(last["RSI14"]), 2) if pd.notna(last["RSI14"]) else None,
                "RSI in Range": cond_rsi,
                "SMA Fast > SMA Slow": cond_cross
            })
        except Exception as e:
            rows.append({"Symbol": sym, "Error": str(e)})
        prog.progress(i/len(symbols), text=f"Processed {sym}")
    prog.empty()

    if rows:
        out = pd.DataFrame(rows).sort_values(["RSI in Range","SMA Fast > SMA Slow"], ascending=[False, False])
        st.dataframe(out, use_container_width=True)
        csv = out.to_csv(index=False).encode("utf-8")
        st.download_button("Download CSV", data=csv, file_name="screener_results.csv", mime="text/csv")
    else:
        st.warning("No results returned.")
else:
    st.info("Set filters on the left, then click **Run Screener**.")
