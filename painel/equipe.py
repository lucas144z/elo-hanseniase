"""Painel da equipe da UBS: semáforo de adesão dos pacientes, ao vivo.

Os dados vêm da API (rotas /equipe/login e /equipe/pacientes), que aplica as regras do
semáforo (api/semaforo.py). Cada equipe só vê os pacientes da própria UBS.

A lista se atualiza sozinha a cada poucos segundos: quando um paciente toca em "Tomei" no app,
o painel avisa e o semáforo muda sem precisar recarregar a página.

Variáveis: ELO_API_URL (padrão http://localhost:8000) e ELO_PAINEL_ATUALIZAR (segundos entre
uma leitura e outra, padrão 5).
"""
import os
import time
from datetime import date, datetime, timedelta, timezone

import pandas as pd
import requests
import streamlit as st

API = os.getenv("ELO_API_URL", "http://localhost:8000").rstrip("/")
FUSO = timezone(timedelta(hours=-3))  # horário de Brasília; o servidor pode estar em UTC
ATUALIZAR_A_CADA = max(2, int(os.getenv("ELO_PAINEL_ATUALIZAR", "5")))  # segundos
DESTAQUE_POR = 60  # segundos que um cartão fica marcado depois de mudar

SITUACAO = {  # emoji, rótulo
    "vermelho": ("🔴", "Risco de abandono"),
    "amarelo": ("🟡", "Atenção"),
    "verde": ("🟢", "Em dia"),
    "concluido": ("⚪", "Concluído"),
}
# nas contagens, o vermelho diminuir é bom (seta verde); no verde, é aumentar
COR_DA_VARIACAO = {"vermelho": "inverse", "amarelo": "off", "verde": "normal", "concluido": "off"}
CHAVES_DA_SESSAO = ("token_equipe", "painel_dados", "lido_em", "leitura_nova", "estado_anterior",
                    "destaques", "contagem_anterior", "variacao")


def dia_mes(valor: str | None, hoje: date) -> str:
    if not valor:
        return "—"
    dia = date.fromisoformat(valor)
    return "Hoje" if dia == hoje else dia.strftime("%d/%m")


def chamar(metodo: str, caminho: str, timeout: float = 90, **kwargs) -> requests.Response | None:
    """Chama a API; a versão publicada pode levar até 1 minuto para acordar. None = sem conexão."""
    try:
        return requests.request(metodo, API + caminho, timeout=timeout, **kwargs)
    except requests.RequestException:
        return None


def ler_painel(token: str, timeout: float) -> tuple[str, dict | None]:
    """Busca o semáforo na API. Situação: "ok", "expirou" (refazer o login) ou "fora" (sem resposta)."""
    r = chamar("GET", "/equipe/pacientes", timeout=timeout,
               headers={"Authorization": f"Bearer {token}"})
    if r is not None and r.status_code == 401:
        return "expirou", None
    if r is None or not r.ok:
        return "fora", None
    return "ok", r.json()


def sair(aviso: str = "") -> None:
    for chave in CHAVES_DA_SESSAO:
        st.session_state.pop(chave, None)
    if aviso:
        st.session_state.aviso_entrada = aviso
    st.rerun()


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
            if r is None:
                st.error(f"Não consegui falar com a API em {API}. Ela está rodando?")
            elif r.ok:
                st.session_state.token_equipe = r.json()["access_token"]
                st.rerun()
            else:
                st.error("Código ou senha inválidos.")
    st.caption("Demonstração: código **EQ-001** e senha **EloTeste123!** (UBS fictícia em "
               "Cuiabá/MT). Cada equipe só vê os pacientes da própria unidade.")


def nova_leitura(dados: dict) -> None:
    """Guarda a leitura e compara com a anterior: o que mudou vira aviso e destaque no cartão."""
    st.session_state.painel_dados = dados
    st.session_state.lido_em = datetime.now(FUSO)
    pacientes = dados["pacientes"]

    atual = {p["codigo"]: p for p in pacientes}
    anteriores = st.session_state.get("estado_anterior")
    st.session_state.estado_anterior = atual
    destaques = st.session_state.setdefault("destaques", {})
    for codigo, p in atual.items():
        antes = (anteriores or {}).get(codigo)
        if antes is None:
            continue  # primeira leitura: nada para comparar
        partes = []
        if p["tomou_hoje"] and not antes["tomou_hoje"]:
            partes.append("registrou a dose de hoje")
        if p["semaforo"] != antes["semaforo"]:
            emoji_antes, emoji_agora = SITUACAO[antes["semaforo"]][0], SITUACAO[p["semaforo"]][0]
            partes.append(f"{emoji_antes} → {emoji_agora} {SITUACAO[p['semaforo']][1].lower()}")
        if partes:
            st.toast(f"**{p['nome']}** {' · '.join(partes)}",
                     icon="✅" if p["tomou_hoje"] else "🔔")
            destaques[codigo] = time.time()

    contagem = {s: sum(p["semaforo"] == s for p in pacientes) for s in SITUACAO}
    anterior = st.session_state.get("contagem_anterior")
    if anterior is not None and anterior != contagem:
        st.session_state.variacao = ({s: contagem[s] - anterior[s] for s in SITUACAO}, time.time())
    st.session_state.contagem_anterior = contagem


def desenhar(atrasado: bool) -> None:
    painel = st.session_state.painel_dados
    pacientes = painel["pacientes"]
    lido_em = st.session_state.lido_em
    hoje = lido_em.date()
    destaques = st.session_state.get("destaques", {})

    # ------------------------------------------------------------------------- cabeçalho
    st.title(painel["ubs"])
    st.caption(f"{painel['municipio']}/{painel['uf']} · {len(pacientes)} pacientes em "
               f"acompanhamento · dados de hoje, {hoje:%d/%m/%Y} · pacientes fictícios")
    if atrasado:
        st.warning(f"Sem resposta da API agora. Mostrando os dados das {lido_em:%H:%M:%S}; "
                   f"tentando de novo a cada {ATUALIZAR_A_CADA} segundos.")
    else:
        st.caption(f"🟢 **Ao vivo:** atualiza sozinho a cada {ATUALIZAR_A_CADA} segundos · "
                   f"última leitura às {lido_em:%H:%M:%S}")

    contagem = st.session_state.contagem_anterior
    variacao, quando = st.session_state.get("variacao", (None, 0.0))
    recente = variacao is not None and time.time() - quando < DESTAQUE_POR
    for coluna, (s, (emoji, rotulo)) in zip(st.columns(4), SITUACAO.items()):
        delta = variacao[s] if recente and variacao[s] else None
        coluna.metric(f"{emoji} {rotulo}", contagem[s], delta=delta,
                      delta_color=COR_DA_VARIACAO[s])

    # ------------------------------------------------------------------------- busca ativa
    st.divider()
    atencao = [p for p in pacientes if p["semaforo"] in ("vermelho", "amarelo")]
    if atencao:
        st.markdown("#### Busca ativa: por onde começar")
        st.caption("Do mais urgente para o menos urgente. Um contato agora evita que a falta vire "
                   "abandono.")
        for p in atencao:
            emoji, _ = SITUACAO[p["semaforo"]]
            agora_ha_pouco = time.time() - destaques.get(p["codigo"], 0) < DESTAQUE_POR
            titulo = f"{emoji} **{p['nome']}** · `{p['codigo']}`"
            if agora_ha_pouco:
                titulo += " · ✨ *atualizado agora*"
            linhas = [titulo, p["motivo"]]
            if p["tomou_hoje"]:
                linhas.append("✅ Registrou a dose de hoje")
            with st.container(border=True):
                a, b, c, d = st.columns([2.2, 1, 1, 1])
                a.markdown("  \n".join(linhas))
                b.metric("Última dose", dia_mes(p["ultima_dose"], hoje))
                adesao = p["adesao_30d"]
                c.metric("Adesão (30 dias)", f"{adesao:.0%}" if adesao is not None else "—")
                d.metric("Próxima dose na UBS", dia_mes(p["proxima_supervisionada"], hoje))
    else:
        st.success("Todos os pacientes estão em dia. 💜")

    # ------------------------------------------------------------------------- tabela
    st.markdown("#### Todos os pacientes")
    tabela = pd.DataFrame([{
        "Situação": " ".join(SITUACAO[p["semaforo"]]),
        "Paciente": p["nome"],
        "Código": p["codigo"],
        "Esquema": p["esquema"],
        "Dia do tratamento": f"{p['dia_atual']} de {p['doses_total']}",
        "Última dose": dia_mes(p["ultima_dose"], hoje),
        "Registrou hoje": "✅" if p["tomou_hoje"] else "",
        "Dias sem registro (até ontem)": p["dias_sem_registro"],
        "Adesão (30 dias)": p["adesao_30d"],
        "Motivo": p["motivo"],
    } for p in pacientes])
    st.dataframe(
        tabela, hide_index=True, width="stretch",
        column_config={"Adesão (30 dias)": st.column_config.ProgressColumn(
            format="percent", min_value=0, max_value=1)},
    )


@st.fragment(run_every=ATUALIZAR_A_CADA)
def painel_ao_vivo(token: str) -> None:
    """Só esta parte da página roda de novo a cada leitura; o resto fica parado."""
    if st.session_state.pop("leitura_nova", False):
        atrasado = False  # a página acabou de ler a API ao abrir
    else:
        situacao, dados = ler_painel(token, timeout=20)
        if situacao == "expirou":
            sair("Sua sessão expirou. Entre de novo.")
        atrasado = situacao != "ok"
        if not atrasado:
            nova_leitura(dados)
    desenhar(atrasado)


# ----------------------------------------------------------------------------- página
token = st.session_state.get("token_equipe")
if not token:
    tela_de_entrada(st.session_state.pop("aviso_entrada", ""))
    st.stop()

with st.spinner("Carregando pacientes… (a versão online pode levar até 1 minuto para acordar)"):
    situacao, dados = ler_painel(token, timeout=90)
if situacao == "expirou":
    sair("Sua sessão expirou. Entre de novo.")
if situacao == "ok":
    nova_leitura(dados)
    st.session_state.leitura_nova = True
elif "painel_dados" not in st.session_state:
    st.error(f"Não consegui falar com a API em {API}. Ela está rodando?")
    st.stop()

with st.sidebar:
    painel = st.session_state.painel_dados
    st.markdown(f"**{painel['profissional']}**  \n{painel['ubs']}")
    if st.button("Sair", width="stretch"):
        sair()

painel_ao_vivo(token)

with st.expander("Como o semáforo é calculado"):
    st.markdown(
        """
As faltas só contam nos dias que já terminaram: a dose de hoje ainda pode ser registrada. O
registro de hoje conta a favor: quem estava sem registrar e voltou hoje sai do vermelho, mas fica
em amarelo, porque a equipe ainda precisa entender por que ele parou.

- 🔴 **Risco de abandono:** 7 dias seguidos ou mais sem registrar a dose.
- 🟡 **Atenção:** voltou a registrar hoje depois de 2 dias ou mais sem registro, 2 a 6 dias
  seguidos sem registro, sem registro da última dose na UBS ou menos de 80% das doses registradas
  nos últimos 30 dias.
- 🟢 **Em dia:** nenhum dos sinais acima.
- ⚪ **Concluído:** o tratamento já terminou.

Os limites são uma escolha do protótipo e devem ser validados com a equipe de saúde. A regra fica
na API (`api/semaforo.py`), não no painel.
"""
    )
