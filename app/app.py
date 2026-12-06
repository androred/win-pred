import streamlit as st

st.set_page_config(
    page_title="World Cup Prediction",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded",
)

pg = st.navigation(
    [
        st.Page("pages/dashboard_insight.py", title="Dashboard Insight", icon=":material/bar_chart:", default=True),
        st.Page("pages/prediksi.py", title="Prediksi", icon=":material/sports_soccer:"),
    ]
)
pg.run()
