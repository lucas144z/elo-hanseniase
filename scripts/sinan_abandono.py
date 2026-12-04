"""Abandono do tratamento da hanseníase nos microdados do SINAN (DATASUS).

Uso (da raiz do repositório, com Python 3.12 ou 3.13):
    python -m pip install -r requirements-dados.txt
    python scripts/sinan_abandono.py

Entradas: microdados HANSBR14 a HANSBR23 (um arquivo nacional por ano), baixados do FTP do
          DATASUS para dados/brutos/sinan/ (pasta fora do GitHub). Cada linha é um caso
          notificado, sem nome nem documento.
Saídas:   dados/tratados/abandono_*.csv e docs/graficos/abandono_*.png

Perguntas:
1. Quantos casos novos abandonam o tratamento? Coortes do Ministério da Saúde: no ano de
   avaliação X entram os casos paucibacilares (PB) diagnosticados em X-1 e os multibacilares (MB)
   diagnosticados em X-2, sem os casos de erro de diagnóstico.
2. Quando o paciente some e quando o abandono aparece no sistema?
3. Quem abandona mais? Regressão logística (abandono x cura) com sexo, idade, raça/cor,
   escolaridade, classificação, incapacidade no diagnóstico, modo de detecção, região e ano.
4. Onde, em Mato Grosso?

Limitação: só entram os casos novos. Quem foi transferido aparece como "transferência", porque o
desfecho na unidade de destino fica em outro registro, sem identificador para juntar os dois.
"""
import json
import logging
import urllib.request
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm
from dbfread import DBF
from pyreaddbc import dbc2dbf

RAIZ = Path(__file__).resolve().parent.parent
BRUTOS = RAIZ / "dados" / "brutos" / "sinan"
TRATADOS = RAIZ / "dados" / "tratados"
GRAFICOS = RAIZ / "docs" / "graficos"

ANOS = range(2014, 2024)  # anos com base final no DATASUS
ANOS_FECHADOS = range(2014, 2023)  # até 2022: tratamentos já encerrados (MB dura até 18 meses)
AVALIACAO = range(2016, 2025)  # anos de avaliação das coortes que os arquivos cobrem
FTP = "ftp://ftp.datasus.gov.br/dissemin/publicos/SINAN/DADOS/FINAIS/HANSBR{:02d}.dbc"
IBGE_MUNICIPIOS_MT = "https://servicodados.ibge.gov.br/api/v1/localidades/estados/51/municipios"
CACHE = BRUTOS / "hans_2014_2023.csv.gz"

COLUNAS = ["DT_DIAG", "NU_IDADE_N", "CS_SEXO", "CS_RACA", "CS_ESCOL_N", "SG_UF", "ID_MN_RESI",
           "AVALIA_N", "CLASSOPERA", "CLASSATUAL", "MODOENTR", "MODODETECT", "DTINICTRAT",
           "DTULTCOMP", "DOSE_RECEB", "DTALTA_N", "TPALTA_N"]
DATAS = ["DT_DIAG", "DTINICTRAT", "DTULTCOMP", "DTALTA_N"]

SAIDA = {"1": "cura", "2": "transferência", "3": "transferência", "4": "transferência",
         "5": "transferência", "9": "transferência", "6": "óbito", "7": "abandono",
         "8": "erro de diagnóstico"}
UF = {"11": "Rondônia", "12": "Acre", "13": "Amazonas", "14": "Roraima", "15": "Pará",
      "16": "Amapá", "17": "Tocantins", "21": "Maranhão", "22": "Piauí", "23": "Ceará",
      "24": "Rio Grande do Norte", "25": "Paraíba", "26": "Pernambuco", "27": "Alagoas",
      "28": "Sergipe", "29": "Bahia", "31": "Minas Gerais", "32": "Espírito Santo",
      "33": "Rio de Janeiro", "35": "São Paulo", "41": "Paraná", "42": "Santa Catarina",
      "43": "Rio Grande do Sul", "50": "Mato Grosso do Sul", "51": "Mato Grosso", "52": "Goiás",
      "53": "Distrito Federal"}
REGIAO = {"1": "Norte", "2": "Nordeste", "3": "Sudeste", "4": "Sul", "5": "Centro-Oeste"}

# Paleta do projeto (ver identidade-visual/README.md)
ROXO, LAVANDA, VERDE, AMBAR, GRAFITE, NEVOA = (
    "#5B2A86", "#B9A3D6", "#2E9E7A", "#E8A33D", "#2B2733", "#F6F3FA")


# ----------------------------------------------------------------------------- leitura
def baixar_e_ler(ano: int) -> pd.DataFrame:
    dbc = BRUTOS / f"HANSBR{ano % 100:02d}.dbc"
    dbf = dbc.with_suffix(".dbf")
    if not dbc.exists():
        print(f"Baixando {dbc.name}...")
        urllib.request.urlretrieve(FTP.format(ano % 100), dbc)
    if not dbf.exists():
        dbc2dbf(str(dbc), str(dbf))
    tabela = DBF(str(dbf), encoding="iso-8859-1", char_decode_errors="replace")
    return pd.DataFrame([{c: registro.get(c) for c in COLUNAS} for registro in tabela])


def carregar() -> pd.DataFrame:
    """Lê os 10 arquivos (a primeira vez demora uns minutos; depois usa o cache)."""
    if CACHE.exists():
        df = pd.read_csv(CACHE, dtype=str, keep_default_na=False)
    else:
        BRUTOS.mkdir(parents=True, exist_ok=True)
        df = pd.concat([baixar_e_ler(ano) for ano in ANOS], ignore_index=True)
        df.to_csv(CACHE, index=False)
        df = pd.read_csv(CACHE, dtype=str, keep_default_na=False)
    for c in DATAS:
        df[c] = pd.to_datetime(df[c], errors="coerce")
    for c in ("NU_IDADE_N", "DOSE_RECEB"):
        df[c] = pd.to_numeric(df[c], errors="coerce")
    for c in df.columns.difference(DATAS + ["NU_IDADE_N", "DOSE_RECEB"]):
        df[c] = df[c].str.strip()
    return df


def preparar(df: pd.DataFrame) -> pd.DataFrame:
    """Casos novos de residentes no Brasil, com as variáveis da análise."""
    df = df[(df.MODOENTR == "1") & df.SG_UF.isin(UF.keys()) & df.DT_DIAG.notna()].copy()
    df["ano_diag"] = df.DT_DIAG.dt.year
    classe = df.CLASSATUAL.where(df.CLASSATUAL.isin(["1", "2"]), df.CLASSOPERA)
    df["classe"] = classe.map({"1": "PB", "2": "MB"})
    df["saida"] = df.TPALTA_N.map(SAIDA).fillna("sem saída registrada")
    df["uf"] = df.SG_UF.map(UF)
    df["regiao"] = df.SG_UF.str[0].map(REGIAO)

    unidade, valor = df.NU_IDADE_N // 1000, df.NU_IDADE_N % 1000
    anos = valor.where(unidade == 4, np.where(unidade.isin([1, 2, 3]), 0, np.nan))
    df["idade"] = pd.cut(anos, [-1, 14, 29, 44, 59, 200],
                         labels=["0 a 14", "15 a 29", "30 a 44", "45 a 59", "60 ou mais"])
    df["sexo"] = df.CS_SEXO.map({"F": "Feminino", "M": "Masculino"})
    df["raca"] = df.CS_RACA.map({"1": "Branca", "2": "Preta", "3": "Amarela", "4": "Parda",
                                 "5": "Indígena"}).fillna("Ignorada")
    # até 2020 o mesmo código aparece com e sem zero à esquerda ("1" e "01")
    escolaridade = df.CS_ESCOL_N.where(df.CS_ESCOL_N == "",
                                       df.CS_ESCOL_N.str.lstrip("0").replace("", "0"))
    df["escolaridade"] = escolaridade.map({
        "0": "Sem escolaridade", "1": "Fundamental incompleto", "2": "Fundamental incompleto",
        "3": "Fundamental incompleto", "4": "Fundamental completo ou médio incompleto",
        "5": "Fundamental completo ou médio incompleto", "6": "Médio completo ou mais",
        "7": "Médio completo ou mais", "8": "Médio completo ou mais",
    }).fillna("Ignorada ou não se aplica")
    df["incapacidade"] = df.AVALIA_N.map({"0": "Grau 0", "1": "Grau 1", "2": "Grau 2"}) \
        .fillna("Não avaliada")
    df["deteccao"] = df.MODODETECT.map({
        "1": "Encaminhamento", "2": "Demanda espontânea", "3": "Exame de contatos ou coletividade",
        "4": "Exame de contatos ou coletividade"}).fillna("Outros ou ignorado")
    return df


# ----------------------------------------------------------------------------- 1. coortes
def indicadores(grupo: pd.DataFrame) -> dict:
    n = len(grupo)
    conta = grupo.saida.value_counts()
    linha = {"casos": n}
    for saida, nome in (("cura", "cura"), ("abandono", "abandono"),
                        ("transferência", "transferencia"), ("óbito", "obito"),
                        ("sem saída registrada", "sem_saida")):
        linha[nome] = int(conta.get(saida, 0))
        linha[f"pct_{nome}"] = round(100 * linha[nome] / n, 1) if n else None
    return linha


def coortes(df: pd.DataFrame) -> pd.DataFrame:
    validos = df[df.saida != "erro de diagnóstico"]
    linhas = []
    for ano in AVALIACAO:
        coorte = validos[((validos.classe == "PB") & (validos.ano_diag == ano - 1))
                         | ((validos.classe == "MB") & (validos.ano_diag == ano - 2))]
        linhas.append({"territorio": "Brasil", "ano_avaliacao": ano, **indicadores(coorte)})
        for uf, grupo in coorte.groupby("uf"):
            linhas.append({"territorio": uf, "ano_avaliacao": ano, **indicadores(grupo)})
    return pd.DataFrame(linhas)


# ----------------------------------------------------------------------------- 2. tempos
def tempos(df: pd.DataFrame) -> pd.DataFrame:
    ab = df[(df.saida == "abandono") & df.ano_diag.isin(ANOS_FECHADOS)].copy()
    inicio = ab.DTINICTRAT.fillna(ab.DT_DIAG)
    ate_sumir = (ab.DTULTCOMP - inicio).dt.days
    ate_registrar = (ab.DTALTA_N - ab.DTULTCOMP).dt.days
    ate_sumir = ate_sumir[(ate_sumir >= 0) & (ate_sumir <= 5 * 365)]
    ate_registrar = ate_registrar[(ate_registrar >= 0) & (ate_registrar <= 5 * 365)]
    linhas = [
        ("abandonos entre os casos novos (diagnóstico de 2014 a 2022)", len(ab), "casos", len(ab)),
        ("início do tratamento até o último comparecimento (mediana)", ate_sumir.median(), "dias",
         len(ate_sumir)),
        ("último comparecimento até o registro do abandono (mediana)", ate_registrar.median(),
         "dias", len(ate_registrar)),
    ]
    for classe, total in (("PB", 6), ("MB", 12)):
        doses = ab.loc[ab.classe == classe, "DOSE_RECEB"].dropna()
        doses = doses[(doses >= 0) & (doses <= total)]
        linhas.append((f"doses supervisionadas recebidas por quem abandonou, {classe} "
                       f"(mediana, de {total})", doses.median(), "doses", len(doses)))
    return pd.DataFrame(linhas, columns=["indicador", "valor", "unidade", "casos_com_dado"])


# ----------------------------------------------------------------------------- 3. perfil
FATORES = {  # variável: (rótulo, categoria de referência)
    "sexo": ("Sexo", "Feminino"),
    "idade": ("Idade", "45 a 59"),
    "raca": ("Raça/cor", "Branca"),
    "escolaridade": ("Escolaridade", "Médio completo ou mais"),
    "classe": ("Classificação", "PB"),
    "incapacidade": ("Incapacidade no diagnóstico", "Grau 0"),
    "deteccao": ("Modo de detecção", "Encaminhamento"),
    "regiao": ("Região", "Sudeste"),
}


def perfil(df: pd.DataFrame) -> pd.DataFrame:
    base = df[df.saida.isin(["cura", "abandono"]) & df.ano_diag.isin(ANOS_FECHADOS)]
    base = base.dropna(subset=list(FATORES)).copy()
    base["abandono"] = (base.saida == "abandono").astype(int)
    base["ano"] = base.ano_diag.astype(str)

    colunas = []
    for var, (_, ref) in FATORES.items():
        cats = [c for c in base[var].astype(str).unique() if c != ref]
        for cat in sorted(cats):
            nome = f"{var}={cat}"
            base[nome] = (base[var].astype(str) == cat).astype(float)
            colunas.append(nome)
    for ano in sorted(base.ano.unique())[1:]:  # efeito de cada ano, só para ajustar
        base[f"ano={ano}"] = (base.ano == ano).astype(float)
        colunas.append(f"ano={ano}")
    modelo = sm.Logit(base.abandono, sm.add_constant(base[colunas])).fit(disp=0)
    ic = modelo.conf_int()

    linhas = []
    for var, (rotulo, ref) in FATORES.items():
        bruto = base.groupby(base[var].astype(str)).abandono.agg(["size", "sum", "mean"])
        for cat in bruto.index:
            nome = f"{var}={cat}"
            linhas.append({
                "fator": rotulo, "categoria": cat, "referencia": ref,
                "casos": int(bruto.loc[cat, "size"]), "abandonos": int(bruto.loc[cat, "sum"]),
                "pct_abandono": round(100 * bruto.loc[cat, "mean"], 1),
                "razao_de_chances": 1.0 if cat == ref else round(np.exp(modelo.params[nome]), 2),
                "ic95_inferior": None if cat == ref else round(np.exp(ic.loc[nome, 0]), 2),
                "ic95_superior": None if cat == ref else round(np.exp(ic.loc[nome, 1]), 2),
                "p": None if cat == ref else float(f"{modelo.pvalues[nome]:.2g}"),
            })
    print(f"Regressão: {int(modelo.nobs)} casos, {int(base.abandono.sum())} abandonos, "
          f"pseudo-R² {modelo.prsquared:.3f}")
    return pd.DataFrame(linhas)


# ----------------------------------------------------------------------------- 4. Mato Grosso
def municipios_mt(df: pd.DataFrame) -> pd.DataFrame:
    mt = df[(df.SG_UF == "51") & df.ano_diag.isin(ANOS_FECHADOS)
            & (df.saida != "erro de diagnóstico")]
    tabela = mt.groupby("ID_MN_RESI").saida.agg(
        casos="size", abandonos=lambda s: int((s == "abandono").sum())).reset_index()
    tabela["pct_abandono"] = (100 * tabela.abandonos / tabela.casos).round(1)
    try:
        with urllib.request.urlopen(IBGE_MUNICIPIOS_MT, timeout=30) as resposta:
            nomes = {str(m["id"])[:6]: m["nome"] for m in json.load(resposta)}
    except OSError:
        nomes = {}
    tabela.insert(1, "municipio", tabela.ID_MN_RESI.map(nomes).fillna(tabela.ID_MN_RESI))
    tabela = tabela.rename(columns={"ID_MN_RESI": "codigo_ibge"})
    return tabela.sort_values("casos", ascending=False)


# ----------------------------------------------------------------------------- gráficos
def estilo(ax, titulo: str, subtitulo: str) -> None:
    ax.set_facecolor(NEVOA)
    ax.figure.set_facecolor(NEVOA)
    ax.set_title(titulo, loc="left", fontsize=15, fontweight="bold", color=ROXO, pad=26)
    ax.text(0, 1.02, subtitulo, transform=ax.transAxes, fontsize=10, color=GRAFITE)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    for lado in ("left", "bottom"):
        ax.spines[lado].set_color("#CFC6DC")
    ax.tick_params(colors=GRAFITE)


def grafico_coortes(tab: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(10, 5.2))
    # coortes avaliadas em 2021 e 2022: tratamento feito durante a pandemia
    ax.axvspan(2020.5, 2022.5, color=AMBAR, alpha=0.12, linewidth=0)
    ax.text(2021.5, 0.4, "tratamento durante\na pandemia", ha="center", fontsize=9, color="#9A6A1F")
    for territorio, cor, largura in (("Brasil", LAVANDA, 2.4), ("Mato Grosso", ROXO, 3)):
        d = tab[tab.territorio == territorio]
        ax.plot(d.ano_avaliacao, d.pct_abandono, color=cor, linewidth=largura, marker="o")
        ultimo = d.iloc[-1]
        ax.text(ultimo.ano_avaliacao + 0.15, ultimo.pct_abandono,
                f"{territorio}  {ultimo.pct_abandono:.1f}%".replace(".", ","),
                color=cor, fontsize=10, fontweight="bold", va="center")
    ax.set_xticks(list(AVALIACAO))
    ax.set_ylim(bottom=0)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    ax.set_xlim(AVALIACAO[0] - 0.3, AVALIACAO[-1] + 1.6)
    estilo(ax, "Em Mato Grosso, 1 em cada 10 pacientes novos abandona o tratamento",
           "% de abandono nas coortes do Ministério da Saúde (PB do ano anterior, MB de dois "
           "anos antes) · SINAN/DATASUS")
    fig.text(0.01, 0.01, "Fonte: microdados do SINAN (HANSBR 2014–2023). Cálculo do grupo Elo; "
             "pode diferir um pouco do oficial, que junta os registros de transferência.",
             fontsize=8, color=GRAFITE)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(GRAFICOS / "abandono_coortes.png", dpi=160)
    plt.close(fig)


def grafico_tempo(t: pd.DataFrame) -> None:
    sumir = t.iloc[1].valor
    registrar = sumir + t.iloc[2].valor
    fig, ax = plt.subplots(figsize=(10, 3.4))
    ax.plot([0, registrar], [0, 0], color=LAVANDA, linewidth=6, solid_capstyle="round", zorder=1)
    ax.plot([sumir, registrar], [0, 0], color=AMBAR, linewidth=6, solid_capstyle="round", zorder=2)
    marcos = [(0, "Início do\ntratamento", ROXO), (sumir, f"Último comparecimento\n"
              f"(mediana: mês {sumir / 30.4:.0f})", ROXO),
              (registrar, f"Abandono registrado\n(mediana: mês {registrar / 30.4:.0f})", AMBAR)]
    for x, texto, cor in marcos:
        ax.scatter([x], [0], s=160, color=cor, zorder=3)
        ax.text(x, 0.35, texto, ha="center", va="bottom", fontsize=10, color=GRAFITE)
    ax.annotate(f"{t.iloc[2].valor / 30.4:.0f} meses até o abandono aparecer no sistema",
                xy=((sumir + registrar) / 2, 0), xytext=((sumir + registrar) / 2, -0.55),
                ha="center", fontsize=11, color="#9A6A1F", fontweight="bold")
    ax.annotate("Com o Elo, a equipe é avisada\nem 2 a 7 dias sem registro", xy=(sumir + 7, 0),
                xytext=(sumir + 7, -1.0), ha="center", fontsize=10, color=VERDE, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=VERDE))
    ax.set_ylim(-1.35, 1.1)
    ax.set_xlim(-25, registrar + 25)
    ax.axis("off")
    estilo(ax, f"O abandono só aparece no sistema {t.iloc[2].valor / 30.4:.0f} meses depois que o "
           "paciente some",
           "Mediana entre os casos novos que abandonaram o tratamento (diagnóstico de 2014 a 2022) "
           "· SINAN/DATASUS")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(GRAFICOS / "abandono_tempo.png", dpi=160)
    plt.close(fig)


def grafico_perfil(p: pd.DataFrame) -> None:
    d = p[p.categoria != p.referencia].copy()
    d = d[~d.categoria.str.startswith(("Ignorad", "Outros", "Não avaliada"))]
    d["rotulo"] = d.fator + ": " + d.categoria
    d = d.sort_values("razao_de_chances")
    fig, ax = plt.subplots(figsize=(10, 0.36 * len(d) + 1.6))
    y = np.arange(len(d))
    cores = [ROXO if v >= 1 else VERDE for v in d.razao_de_chances]
    ax.hlines(y, d.ic95_inferior, d.ic95_superior, color=cores, linewidth=2)
    ax.scatter(d.razao_de_chances, y, color=cores, s=40, zorder=3)
    ax.axvline(1, color=GRAFITE, linewidth=1, linestyle="--")
    ax.set_yticks(y, d.rotulo, fontsize=9)
    ax.set_xscale("log")
    marcas = [0.5, 0.75, 1, 1.5, 2, 2.5]
    ax.xaxis.set_major_locator(plt.FixedLocator(marcas))
    ax.xaxis.set_minor_locator(plt.NullLocator())
    ax.xaxis.set_major_formatter(plt.FixedFormatter([f"{m:g}".replace(".", ",") for m in marcas]))
    ax.set_xlim(0.5, 2.6)
    ax.set_xlabel("menos chance de abandonar  ←  1 = igual à referência  →  mais chance",
                  fontsize=9, color=GRAFITE)
    estilo(ax, "Jovens de 15 a 29 anos têm o dobro de chance de abandonar",
           "Razão de chances ajustada (abandono x cura), intervalo de 95% · casos novos de "
           "2014 a 2022 · SINAN")
    referencias = "; ".join(f"{rotulo.lower()}: {ref}" for rotulo, ref in FATORES.values())
    fig.text(0.01, 0.005, f"Comparação com: {referencias}. O modelo também ajusta pelo ano do "
             "diagnóstico.", fontsize=7.5, color=GRAFITE, wrap=True)
    fig.tight_layout(rect=(0, 0.035, 1, 1))
    fig.savefig(GRAFICOS / "abandono_perfil.png", dpi=160)
    plt.close(fig)


# ----------------------------------------------------------------------------- main
def main() -> None:
    plt.rcParams["font.family"] = ["Inter", "Segoe UI", "DejaVu Sans"]
    logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
    TRATADOS.mkdir(parents=True, exist_ok=True)
    GRAFICOS.mkdir(parents=True, exist_ok=True)

    df = preparar(carregar())
    print(f"{len(df)} casos novos de residentes no Brasil, diagnóstico de 2014 a 2023.")

    tab_coortes = coortes(df)
    tab_tempos = tempos(df)
    tab_perfil = perfil(df)
    tab_mt = municipios_mt(df)

    saidas = {"abandono_coortes.csv": tab_coortes, "abandono_tempos.csv": tab_tempos,
              "abandono_perfil.csv": tab_perfil, "abandono_municipios_mt.csv": tab_mt}
    for nome, tabela in saidas.items():
        tabela.to_csv(TRATADOS / nome, index=False, encoding="utf-8-sig")

    grafico_coortes(tab_coortes)
    grafico_tempo(tab_tempos)
    grafico_perfil(tab_perfil)
    print("Tabelas em dados/tratados/ e gráficos em docs/graficos/.")


if __name__ == "__main__":
    main()
