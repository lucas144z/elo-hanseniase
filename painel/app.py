"""Painel epidemiológico do Elo.

Rodar da raiz do repositório:
    streamlit run painel/app.py

Dados: dados/tratados/ (SINAN/TABNET), gerados por scripts/tratar_dados.py.
Cores e escolhas de gráfico seguem o Sugestoes.md: uma cor de destaque por gráfico
(roxo), contexto em lavanda/cinza, âmbar só para a pandemia e títulos que dizem a
conclusão.
"""
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

DADOS = Path(__file__).resolve().parent.parent / "dados" / "tratados"

# Paleta do Elo (identidade-visual/README.md)
ROXO = "#5B2A86"
LAVANDA = "#B9A3D6"
VERDE = "#2E9E7A"
AMBAR = "#E8A33D"
GRAFITE = "#2B2733"
NEVOA = "#F6F3FA"
CINZA_CONTEXTO = "#C9C2D3"

ULTIMO_ANO_COMPLETO = 2025  # 2026 só tem dados até junho
ANOS_PARCIAIS = (2024, 2025)  # ainda podem subir (nota do TABNET)
PANDEMIA = (2020, 2021)
PERIODOS = {  # escolha analítica, definida antes de olhar os números (Sugestoes.md, item 2)
    "Pré-pandemia": (2011, 2019),
    "Pandemia": (2020, 2021),
    "Pós-pandemia": (2022, 2025),
}
FONTE = ("Fonte: SINAN/TABNET — Ministério da Saúde. Extração de jul/2026; "
         "2024 e 2025 ainda parciais.")

st.set_page_config(page_title="Elo · Painel epidemiológico", page_icon="💜", layout="wide")


# ----------------------------------------------------------------------------- dados
@st.cache_data
def carregar() -> tuple[pd.DataFrame, pd.DataFrame]:
    brasil = pd.read_csv(DADOS / "hanseniase_brasil_sexo.csv", encoding="utf-8-sig")
    uf = pd.read_csv(DADOS / "hanseniase_uf.csv", encoding="utf-8-sig")
    brasil = brasil[brasil["ano"] <= ULTIMO_ANO_COMPLETO].reset_index(drop=True)
    uf = uf[uf["ano"] <= ULTIMO_ANO_COMPLETO].reset_index(drop=True)
    return brasil, uf


def fmt(n: float) -> str:
    """12345 -> '12.345' (separador brasileiro)."""
    return f"{n:,.0f}".replace(",", ".")


def pct(x: float, sinal: bool = True) -> str:
    s = f"{x:+.1%}" if sinal else f"{x:.1%}"
    return s.replace(".", ",")


def layout(fig: go.Figure, altura: int = 420) -> go.Figure:
    """Estilo limpo: sem bordas, grade leve só no eixo y, fonte do projeto."""
    fig.update_layout(
        height=altura,
        template="simple_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, Segoe UI, sans-serif", color=GRAFITE, size=13),
        margin=dict(l=10, r=10, t=20, b=10),
        showlegend=False,
        hoverlabel=dict(bgcolor="white", font_size=13),
        separators=",.",
    )
    fig.update_yaxes(showgrid=True, gridcolor="rgba(185,163,214,0.35)", zeroline=False,
                     showline=False, ticks="")
    fig.update_xaxes(showline=True, linecolor=LAVANDA, ticks="")
    return fig


def faixa_pandemia(fig: go.Figure, ini: int, fim: int) -> None:
    """Faixa âmbar em 2020–2021, só se o período escolhido incluir esses anos."""
    if ini <= PANDEMIA[1] and fim >= PANDEMIA[0]:
        fig.add_vrect(x0=PANDEMIA[0] - 0.5, x1=PANDEMIA[1] + 0.5, fillcolor=AMBAR,
                      opacity=0.12, line_width=0, layer="below",
                      annotation_text="pandemia", annotation_position="top left",
                      annotation_font_color=AMBAR)


def titulo(texto: str, sub: str) -> None:
    st.markdown(f"#### {texto}")
    st.caption(sub)


brasil_todo, uf_todo = carregar()
UFS = [c for c in uf_todo.columns if c != "ano"]

# ----------------------------------------------------------------------------- filtros
with st.sidebar:
    st.image(str(Path(__file__).resolve().parent.parent / "identidade-visual" / "logo.png"),
             width="stretch")
    st.markdown("### Filtros")
    ano_min, ano_max = int(uf_todo["ano"].min()), ULTIMO_ANO_COMPLETO
    ini, fim = st.slider("Período", ano_min, ano_max, (2011, ano_max))
    destaque = st.selectbox("UF em destaque", UFS, index=UFS.index("Mato Grosso"))
    ufs_sel = st.multiselect("UFs no gráfico", UFS, default=UFS)
    if destaque not in ufs_sel:
        ufs_sel = [destaque] + ufs_sel
    st.divider()
    st.caption("Dados públicos e agregados. Nenhum dado de paciente é usado aqui.")

brasil = brasil_todo[brasil_todo["ano"].between(ini, fim)]
uf = uf_todo[uf_todo["ano"].between(ini, fim)]

# ----------------------------------------------------------------------------- cabeçalho
st.title("Hanseníase no Brasil")
st.markdown(
    "Casos novos diagnosticados por ano. O Elo nasce para que quem começa o tratamento "
    "**termine** o tratamento — este painel mostra onde e quanto a doença ainda aparece."
)
st.caption(FONTE)

if brasil.empty:
    st.info("A série nacional começa em 2011. Escolha um período que termine em 2011 ou "
            "depois para ver os números do Brasil; o gráfico por UF continua abaixo.")
elif ini < 2011:
    st.caption("ℹ️ A série nacional (TABNET) começa em 2011; a série por UF vai desde 2001.")

# ----------------------------------------------------------------------------- números de destaque
if not brasil.empty:
    ult = brasil.iloc[-1]
    ant = brasil.iloc[-2] if len(brasil) > 1 else None
    total = brasil["casos"].sum()
    homens = brasil["masculino"].sum() / total

    c1, c2, c3, c4 = st.columns(4)
    c1.metric(f"Casos novos {int(brasil['ano'].min())}–{int(ult['ano'])}", fmt(total))
    c2.metric(
        f"Casos em {int(ult['ano'])}" + (" *" if ult["ano"] in ANOS_PARCIAIS else ""),
        fmt(ult["casos"]),
        delta=pct(ult["casos"] / ant["casos"] - 1) + f" vs {int(ant['ano'])}" if ant is not None else None,
        delta_color="off",
    )
    c3.metric("Média por ano", fmt(brasil["casos"].mean()))
    c4.metric("Casos em homens", pct(homens, sinal=False))
    if ult["ano"] in ANOS_PARCIAIS:
        st.caption("\\* Ano ainda parcial no TABNET: o número tende a subir com a digitação "
                   "tardia das fichas.")

    # ------------------------------------------------------------------------- série nacional
    st.divider()
    tem_pandemia = {2019, 2020}.issubset(set(brasil["ano"]))
    if tem_pandemia:
        c19 = int(brasil.loc[brasil.ano == 2019, "casos"].iloc[0])
        c20 = int(brasil.loc[brasil.ano == 2020, "casos"].iloc[0])
        queda = c20 / c19 - 1
        titulo(f"Em 2020 os diagnósticos caíram {pct(queda).lstrip('-+')}: menos diagnóstico, "
               "não necessariamente menos doença",
               f"Casos novos de hanseníase no Brasil por ano de diagnóstico, "
               f"{int(brasil.ano.min())}–{int(brasil.ano.max())}. Em âmbar, os anos da pandemia.")
    else:
        titulo("Casos novos de hanseníase no Brasil",
               f"Por ano de diagnóstico, {int(brasil.ano.min())}–{int(brasil.ano.max())}.")

    cores = [AMBAR if a in range(PANDEMIA[0], PANDEMIA[1] + 1) else ROXO for a in brasil.ano]
    fig = go.Figure(go.Bar(
        x=brasil.ano, y=brasil.casos, marker_color=cores,
        hovertemplate="<b>%{x}</b><br>%{y:,.0f} casos novos<extra></extra>",
    ))
    if tem_pandemia:
        fig.add_annotation(x=2020, y=c20, text=f"{pct(queda)} vs 2019", showarrow=True,
                           arrowhead=0, ax=55, ay=-45, font=dict(color=GRAFITE, size=12),
                           arrowcolor=GRAFITE)
    fig.update_xaxes(tickmode="linear", dtick=1)
    st.plotly_chart(layout(fig), width="stretch", config={"displayModeBar": False})

    # ------------------------------------------------------------------------- períodos + sexo
    col_a, col_b = st.columns(2)

    with col_a:
        linhas = []
        for nome, (a, b) in PERIODOS.items():
            d = brasil_todo[brasil_todo.ano.between(a, b)]
            linhas.append({"periodo": f"{nome}<br>({a}–{b})", "nome": nome,
                           "media": d.casos.mean()})
        per = pd.DataFrame(linhas)
        pre = per.loc[per.nome == "Pré-pandemia", "media"].iloc[0]
        pos = per.loc[per.nome == "Pós-pandemia", "media"].iloc[0]
        rel = "abaixo" if pos < pre else "acima"
        titulo(f"Depois da pandemia, a média anual segue {pct(pos / pre - 1).lstrip('-+')} "
               f"{rel} do período anterior",
               "Média de casos novos por ano em cada período (Brasil). Comparação "
               "exploratória: dados anuais e 2024–2025 parciais.")
        cores_p = [CINZA_CONTEXTO, AMBAR, ROXO]
        fig = go.Figure(go.Bar(
            x=per.periodo, y=per.media, marker_color=cores_p,
            text=[fmt(v) for v in per.media], textposition="outside",
            hovertemplate="%{x}<br>%{y:,.0f} casos/ano<extra></extra>",
        ))
        fig.update_yaxes(range=[0, per.media.max() * 1.18], showticklabels=False, showgrid=False)
        st.plotly_chart(layout(fig, 360), width="stretch", config={"displayModeBar": False})

    with col_b:
        titulo(f"{pct(homens, sinal=False)} dos casos são em homens",
               f"Casos novos por sexo, Brasil, {int(brasil.ano.min())}–{int(brasil.ano.max())}.")
        fig = go.Figure()
        for col, nome, cor, larg in (("feminino", "Mulheres", LAVANDA, 2),
                                     ("masculino", "Homens", ROXO, 3)):
            fig.add_trace(go.Scatter(
                x=brasil.ano, y=brasil[col], mode="lines", name=nome,
                line=dict(color=cor, width=larg),
                hovertemplate=f"<b>%{{x}}</b><br>{nome}: %{{y:,.0f}}<extra></extra>",
            ))
            fig.add_annotation(x=brasil.ano.iloc[-1], y=brasil[col].iloc[-1], text=nome,
                               showarrow=False, xanchor="left", xshift=6,
                               font=dict(color=cor, size=12))
        faixa_pandemia(fig, int(brasil.ano.min()), int(brasil.ano.max()))
        fig.update_yaxes(rangemode="tozero")
        fig.update_xaxes(range=[brasil.ano.min() - 0.3,
                                brasil.ano.max() + (brasil.ano.max() - brasil.ano.min()) * 0.2 + 1])
        st.plotly_chart(layout(fig, 360), width="stretch", config={"displayModeBar": False})

# ----------------------------------------------------------------------------- por UF
st.divider()
ult_uf = uf.iloc[-1]
ano_uf = int(ult_uf["ano"])
outros = [u for u in ufs_sel if u != destaque]
soma_outros = int(ult_uf[outros].sum()) if outros else 0
v_dest = int(ult_uf[destaque])

if outros and v_dest > soma_outros:
    lista = outros[0] if len(outros) == 1 else ", ".join(outros[:-1]) + " e " + outros[-1]
    titulo(f"{destaque} teve mais casos em {ano_uf} que {lista}" + (" somados" if len(outros) > 1 else ""),
           f"Casos novos por ano de diagnóstico, {ini}–{fim}. "
           f"{destaque}: {fmt(v_dest)} · demais somados: {fmt(soma_outros)} em {ano_uf}.")
else:
    titulo(f"Casos novos de hanseníase por UF, com {destaque} em destaque",
           f"Por ano de diagnóstico, {ini}–{fim}.")

fig = go.Figure()
for u in outros + [destaque]:  # destaque por último, fica por cima
    e_dest = u == destaque
    cor = ROXO if e_dest else CINZA_CONTEXTO
    fig.add_trace(go.Scatter(
        x=uf.ano, y=uf[u], mode="lines", name=u,
        line=dict(color=cor, width=3.5 if e_dest else 1.8),
        hovertemplate=f"<b>{u}</b> · %{{x}}<br>%{{y:,.0f}} casos<extra></extra>",
    ))
# rótulos diretos no fim das linhas, afastando os que ficariam sobrepostos
fim_vals = sorted((int(uf[u].iloc[-1]), u) for u in ufs_sel)  # de baixo para cima
y_max = max(int(uf[ufs_sel].max().max()), 1)
min_gap = y_max * 0.055
ys, ult_y = {}, None
for v, u in fim_vals:
    y = v if ult_y is None else max(v, ult_y + min_gap)
    ys[u], ult_y = y, y
for u in ufs_sel:
    e_dest = u == destaque
    fig.add_annotation(x=uf.ano.iloc[-1], y=ys[u], text=f"<b>{u}</b>" if e_dest else u,
                       showarrow=False, xanchor="left", xshift=8,
                       font=dict(color=ROXO if e_dest else "#8A8198", size=12))
faixa_pandemia(fig, ini, fim)
fig.update_yaxes(rangemode="tozero")
passo = 1 if fim - ini <= 12 else 2 if fim - ini <= 24 else 5
fig.update_xaxes(range=[ini - 0.3, fim + (fim - ini) * 0.16 + 1],
                 tickvals=list(range(fim, ini - 1, -passo))[::-1])
st.plotly_chart(layout(fig, 460), width="stretch", config={"displayModeBar": False})

# ranking do último ano do período
rank = (ult_uf[ufs_sel].astype(int).sort_values().rename("casos").reset_index()
        .rename(columns={"index": "uf"}))
col_r, col_t = st.columns([1, 1])
with col_r:
    titulo(f"Ranking em {ano_uf}", "Casos novos no último ano do período escolhido.")
    fig = go.Figure(go.Bar(
        x=rank.casos, y=rank.uf, orientation="h",
        marker_color=[ROXO if u == destaque else CINZA_CONTEXTO for u in rank.uf],
        text=[fmt(v) for v in rank.casos], textposition="outside",
        hovertemplate="%{y}: %{x:,.0f}<extra></extra>",
    ))
    fig.update_xaxes(showticklabels=False, showgrid=False, showline=False,
                     range=[0, rank.casos.max() * 1.2])
    fig.update_yaxes(showgrid=False)
    st.plotly_chart(layout(fig, 60 + 50 * len(rank)), width="stretch",
                    config={"displayModeBar": False})

with col_t:
    titulo("Variação por UF", f"Casos em {fim} comparados a 2019 (antes da pandemia) e ao "
           f"primeiro ano do período ({ini}).")
    base19 = uf_todo.loc[uf_todo.ano == 2019, ufs_sel].iloc[0]
    base_ini = uf.iloc[0][ufs_sel]
    tab = pd.DataFrame({
        "UF": ufs_sel,
        f"Casos {fim}": [fmt(ult_uf[u]) for u in ufs_sel],
        "vs 2019": [pct(ult_uf[u] / base19[u] - 1) for u in ufs_sel],
        f"vs {ini}": [pct(ult_uf[u] / base_ini[u] - 1) if base_ini[u] else "—" for u in ufs_sel],
    })
    st.dataframe(tab, hide_index=True, width="stretch")

# ----------------------------------------------------------------------------- notas e dados
st.divider()
with st.expander("Como ler estes números (limitações)"):
    st.markdown(
        f"""
- **São casos diagnosticados e notificados**, não a quantidade real de doença. Uma queda pode
  significar menos busca por atendimento ou menos capacidade de diagnóstico — foi o que se viu em
  2020–2021, quando as unidades atenderam menos.
- **2024 e 2025 são parciais**: os municípios continuam digitando fichas depois do fechamento,
  então esses anos tendem a subir. 2026 (só até junho) fica fora do painel.
- **Contagens absolutas não comparam UFs de tamanhos diferentes.** O próximo passo é dividir pela
  população do IBGE e mostrar a *taxa de detecção por 100 mil habitantes*.
- **Cura e abandono** — o indicador que o Elo quer melhorar — virão dos microdados do SINAN
  (PySUS), por município.
- A divisão em pré-pandemia / pandemia / pós-pandemia é uma escolha analítica; a comparação é
  exploratória e não demonstra causa.

{FONTE}
"""
    )

with st.expander("Ver e baixar os dados"):
    a, b = st.columns(2)
    with a:
        st.markdown("**Brasil, por sexo**")
        st.dataframe(brasil, hide_index=True, width="stretch")
        st.download_button("Baixar CSV (Brasil)", brasil.to_csv(index=False).encode("utf-8-sig"),
                           "hanseniase_brasil_sexo.csv", "text/csv")
    with b:
        st.markdown("**Por UF**")
        st.dataframe(uf[["ano"] + ufs_sel], hide_index=True, width="stretch")
        st.download_button("Baixar CSV (UFs)",
                           uf[["ano"] + ufs_sel].to_csv(index=False).encode("utf-8-sig"),
                           "hanseniase_uf.csv", "text/csv")
