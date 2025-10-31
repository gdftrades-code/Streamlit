
import streamlit as st
import plotly.express as px
import pandas as pd
import datetime as dt

from services.barchart_client import get_history
from analysis.indicators import sma, rsi, macd, bollinger

st.set_page_config(page_title="Single Symbol", layout="wide")

st.sidebar.header("Single Symbol")
symbol = st.sidebar.text_input("Symbol", value="AAPL")
start = st.sidebar.date_input("Start Date", dt.date.today() - dt.timedelta(days=365))
end = st.sidebar.date_input("End Date", dt.date.today())

st.title("Single Symbol Analysis")

if symbol:
    df = get_history(symbol.upper(), start, end)
    if df.empty:
        st.error("No data returned for this symbol/date range.")
    else:
        df["SMA20"] = sma(df["close"], 20)
        df["SMA50"] = sma(df["close"], 50)
        df["RSI14"] = rsi(df["close"], 14)
        m_line, signal, hist = macd(df["close"])
        df["MACD"] = m_line
        df["MACD_signal"] = signal
        up, mid, low = bollinger(df["close"], 20, 2.0)
        df["BB_upper"], df["BB_mid"], df["BB_lower"] = up, mid, low

        # Price chart
        fig = px.line(df, x="date", y=["close","SMA20","SMA50"], title=f"{symbol} Price + SMAs")
        st.plotly_chart(fig, use_container_width=True)

        # RSI
        fig_rsi = px.line(df, x="date", y="RSI14", title="RSI(14)")
        st.plotly_chart(fig_rsi, use_container_width=True)

        # MACD
        fig_macd = px.line(df, x="date", y=["MACD","MACD_signal"], title="MACD")
        st.plotly_chart(fig_macd, use_container_width=True)

        # Bollinger (as table preview)
        st.subheader("Latest Snapshot")
        st.write(df.tail(5)[["date","close","BB_lower","BB_mid","BB_upper","RSI14","MACD","MACD_signal"]])
else:
    st.info("Enter a symbol in the sidebar.")
