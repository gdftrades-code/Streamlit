
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="Wealth Console", layout="wide")

st.title("Wealth Console")
st.markdown(
    """
Welcome! Use the pages in the left sidebar to:
- **Screener**: filter symbols by simple technical signals and export results.
- **Single Symbol**: analyze a symbol with charts and indicators.

**Data**: Uses Barchart OnDemand if `BARCHART_API_KEY` is configured. Otherwise runs in **Demo Mode** (synthetic prices).
"""
)

st.info("Tip: Add your `BARCHART_API_KEY` to `.env` or Streamlit Secrets to enable live data.")
