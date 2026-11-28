# Painel epidemiológico

Streamlit + Plotly, com os dados do SINAN/TABNET de [`dados/tratados/`](../dados/tratados/).
Responsável: Christian.

## Como rodar

Da raiz do repositório:

```bash
pip install -r requirements.txt
streamlit run painel/app.py
```

Abre em **http://localhost:8501**.

## O que o painel mostra

- **Números de destaque:** total de casos novos no período, casos no último ano (com variação), média anual e % em homens.
- **Série nacional (2011–2025):** barras com os anos da pandemia (2020–2021) em âmbar e a queda de 2020 anotada.
- **Comparação por períodos:** média anual pré-pandemia (2011–2019), pandemia (2020–2021) e pós-pandemia (2022–2025) — comparação exploratória, como sugere o `Sugestoes.md`.
- **Casos por sexo:** homens em destaque, mulheres como contexto.
- **Casos por UF (2001–2025):** uma UF em destaque (padrão: Mato Grosso), as demais em cinza, com rótulos diretos; ranking do último ano e tabela de variação vs 2019.
- **Limitações e dados:** notas de leitura (anos parciais, contagem ≠ incidência, falta de taxa por 100 mil) e download dos CSVs filtrados.

**Filtros (barra lateral):** período, UF em destaque e quais UFs aparecem.

Cores seguem a paleta do Elo e o `Sugestoes.md`: roxo para a série principal, cinza/lavanda para contexto, âmbar só para a pandemia, e títulos que dizem a conclusão do gráfico.
