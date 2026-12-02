"""Painel da equipe da UBS: semáforo de adesão dos pacientes.

Os dados vêm da API (rotas /equipe/login e /equipe/pacientes), que aplica as regras do
semáforo (api/semaforo.py). Cada equipe só vê os pacientes da própria UBS.
Endereço da API: variável ELO_API_URL (padrão http://localhost:8000).
"""
import os
from datetime import date, datetime, timedelta, timezone

import pandas as pd
import requests
import streamlit as st

API = os.getenv("ELO_API_URL", "http://localhost:8000").rstrip("/")
HOJE = datetime.now(timezone(timedelta(hours=-3))).date()  # o servidor pode estar em UTC

SITUACAO = {  # emoji, rótulo
    "vermelho": ("🔴", "Risco de abandono"),
    "amarelo": ("🟡", "Atenção"),
    "verde": ("🟢", "Em dia"),
    "concluido": ("⚪", "Concluído"),
}


def dia_mes(valor: str | None) -> str:
    return date.fromisoformat(valor).strftime("%d/%m") if valor else "—"


def chamar(metodo: str, caminho: str, **kwargs) -> requests.Response | None:
    """Chama a API; a versão publicada pode levar até 1 minuto para acordar."""
    try:
        return requests.request(metodo, API + caminho, timeout=90, **kwargs)
    except requests.RequestException:
        st.error(f"Não consegui falar com a API em {API}. Ela está rodando?")
        return None


def tela_de_entrada(aviso: str = "") -> None:
    st.title("Equipe da UBS")
    st.markdown("Acompanhe a adesão dos seus pacientes e saiba **quem procurar primeiro**.")
    if aviso:
        st.warning(aviso)
    with st.form("entrada", border=True, width=420):
        codigo = st.text_input("Código do profissional", placeholder="EQ-001")
        senha = st.text_input("Senha", type="password")
        if st.form_submit_button("Entrar", type="primary", width="stretch"):
            with st.spinner("Conectando ao servidor…"):
                r = chamar("POST", "/equipe/login", json={"codigo": codigo, "senha": senha})
            if r is not None and r.ok:
                st.session_state.token_equipe = r.json()["access_token"]
                st.rerun()
            elif r is not None:
                st.error("Código ou senha inválidos.")
    st.caption("Demonstração: código **EQ-001** e senha **EloTeste123!** (UBS fictícia em "
               "Cuiabá/MT). Cada equipe só vê os pacientes da própria unidade.")


token = st.session_state.get("token_equipe")
if not token:
    tela_de_entrada()
    st.stop()

with st.spinner("Carregando pacientes…"):
    r = chamar("GET", "/equipe/pacientes", headers={"Authorization": f"Bearer {token}"})
if r is None:
    st.stop()
if r.status_code == 401:
    del st.session_state["token_equipe"]
    tela_de_entrada("Sua sessão expirou. Entre de novo.")
    st.stop()
r.raise_for_status()
painel = r.json()
pacientes = painel["pacientes"]

with st.sidebar:
    st.markdown(f"**{painel['profissional']}**  \n{painel['ubs']}")
    if st.button("Sair", width="stretch"):
        del st.session_state["token_equipe"]
        st.rerun()

# ----------------------------------------------------------------------------- cabeçalho
st.title(painel["ubs"])
st.caption(f"{painel['municipio']}/{painel['uf']} · {len(pacientes)} pacientes em acompanhamento "
           f"· dados de hoje, {HOJE:%d/%m/%Y} · pacientes fictícios")

contagem = {s: sum(p["semaforo"] == s for p in pacientes) for s in SITUACAO}
colunas = st.columns(4)
for coluna, (s, (emoji, rotulo)) in zip(colunas, SITUACAO.items()):
    coluna.metric(f"{emoji} {rotulo}", contagem[s])

# ----------------------------------------------------------------------------- busca ativa
st.divider()
atencao = [p for p in pacientes if p["semaforo"] in ("vermelho", "amarelo")]
if atencao:
    st.markdown("#### Busca ativa: por onde começar")
    st.caption("Do mais urgente para o menos urgente. Um contato agora evita que a falta vire "
               "abandono.")
    for p in atencao:
        emoji, rotulo = SITUACAO[p["semaforo"]]
        with st.container(border=True):
            a, b, c, d = st.columns([2.2, 1, 1, 1])
            a.markdown(f"{emoji} **{p['nome']}** · `{p['codigo']}`  \n{p['motivo']}")
            b.metric("Última dose", dia_mes(p["ultima_dose"]))
            adesao = p["adesao_30d"]
            c.metric("Adesão (30 dias)", f"{adesao:.0%}" if adesao is not None else "—")
            d.metric("Próxima dose na UBS", dia_mes(p["proxima_supervisionada"]))
else:
    st.success("Todos os pacientes estão em dia. 💜")

# ----------------------------------------------------------------------------- tabela
st.markdown("#### Todos os pacientes")
tabela = pd.DataFrame([{
    "Situação": " ".join(SITUACAO[p["semaforo"]]),
    "Paciente": p["nome"],
    "Código": p["codigo"],
    "Esquema": p["esquema"],
    "Dia do tratamento": f"{p['dia_atual']} de {p['doses_total']}",
    "Última dose": dia_mes(p["ultima_dose"]),
    "Dias sem registro": p["dias_sem_registro"],
    "Adesão (30 dias)": p["adesao_30d"],
    "Registrou hoje": "✓" if p["tomou_hoje"] else "",
    "Motivo": p["motivo"],
} for p in pacientes])
st.dataframe(
    tabela, hide_index=True, width="stretch",
    column_config={"Adesão (30 dias)": st.column_config.ProgressColumn(
        format="percent", min_value=0, max_value=1)},
)

with st.expander("Como o semáforo é calculado"):
    st.markdown(
        """
Só contam os dias que já terminaram: a dose de hoje ainda pode ser registrada.

- 🔴 **Risco de abandono:** 7 dias seguidos ou mais sem registrar a dose.
- 🟡 **Atenção:** 2 a 6 dias seguidos sem registro, sem registro da última dose na UBS ou menos
  de 80% das doses registradas nos últimos 30 dias.
- 🟢 **Em dia:** nenhum dos sinais acima.
- ⚪ **Concluído:** o tratamento já terminou.

Os limites são uma escolha do protótipo e devem ser validados com a equipe de saúde. A regra fica
na API (`api/semaforo.py`), não no painel.
"""
    )
