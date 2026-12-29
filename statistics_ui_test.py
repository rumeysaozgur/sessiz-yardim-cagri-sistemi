import streamlit as st

from statistics_panel import show_statistics

st.set_page_config(
    page_title="SilentCare AI - İstatistik Testi",
    page_icon="📊",
    layout="wide"
)

show_statistics()