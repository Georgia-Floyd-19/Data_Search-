import streamlit as st

st.set_page_config(
    page_title="DataSearch",
    page_icon=None,
    layout="wide",
)

st.title("DataSearch")
st.subheader("Exploration de donnees en langage naturel")

st.write(
    "Bienvenue sur DataSearch. "
    "Posez une question metier en langage naturel pour interroger votre base de donnees PostgreSQL."
)

if "connected" not in st.session_state:
    st.session_state.connected = False

if not st.session_state.connected:
    st.info("Aucune source de donnee configuree. Veuillez connecter votre base PostgreSQL.")
else:
    st.success("Source de donnee connectee.")