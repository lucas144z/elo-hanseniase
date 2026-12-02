"""Painéis do Elo (Streamlit).

Rodar da raiz do repositório:
    streamlit run painel/app.py

- Hanseníase no Brasil (epidemiologico.py): dados públicos do SINAN/TABNET.
- Equipe da UBS (equipe.py): semáforo de adesão dos pacientes, com login da equipe.
"""
import streamlit as st

st.set_page_config(page_title="Elo · Painéis", page_icon="💜", layout="wide")

pagina = st.navigation([
    st.Page("epidemiologico.py", title="Hanseníase no Brasil", icon="📊", default=True),
    st.Page("equipe.py", title="Equipe da UBS", icon="🩺", url_path="equipe"),
])
pagina.run()
