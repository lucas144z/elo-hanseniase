# Painéis (Streamlit)

O `app.py` só monta o menu com as duas páginas:

| Página | Arquivo | Dados |
|---|---|---|
| Hanseníase no Brasil (painel epidemiológico) | `epidemiologico.py` | SINAN/TABNET de [`dados/tratados/`](../dados/tratados/). Responsável: Christian |
| Equipe da UBS (semáforo de adesão) | `equipe.py` | API do Elo (`/equipe/login` e `/equipe/pacientes`) |

## Como rodar

Da raiz do repositório:

```bash
pip install -r requirements.txt
streamlit run painel/app.py
```

Abre em **http://localhost:8501**. A página **Equipe da UBS** precisa da API rodando
(`python -m uvicorn api.main:app`); entre com o código **`EQ-001`** e a senha **`EloTeste123!`**.
Se a API estiver em outro endereço, defina a variável `ELO_API_URL`.

## Equipe da UBS

A enfermeira entra com o código da equipe e vê só os pacientes da própria UBS, do mais urgente
ao em dia:

- 🔴 **Risco de abandono:** 7 dias seguidos ou mais sem registrar a dose;
- 🟡 **Atenção:** voltou a registrar hoje depois de 2 dias ou mais sem registro, 2 a 6 dias sem
  registro, sem registro da última dose na UBS ou menos de 80% das doses registradas nos últimos
  30 dias;
- 🟢 **Em dia** e ⚪ **Concluído**.

A página mostra a contagem de cada cor, os cartões de **busca ativa** (motivo, última dose, adesão
e próxima dose na UBS) e a tabela com todos os pacientes. A regra fica na API
([`api/semaforo.py`](../api/semaforo.py)), não no painel.

**Ao vivo:** a página lê a API de novo a cada 5 segundos (variável `ELO_PAINEL_ATUALIZAR`). Quando
um paciente toca em "Tomei", aparece um aviso no canto da tela, o cartão fica marcado como
"atualizado agora" e a contagem de cada cor mostra a variação. Se a API não responder numa leitura,
a página continua mostrando os últimos dados e avisa o horário deles, em vez de ficar em branco.

## Painel epidemiológico

### O que o painel mostra

- **Números de destaque:** total de casos novos no período, casos no último ano (com variação), média anual e % em homens.
- **Série nacional (2011–2025):** barras com os anos da pandemia (2020–2021) em âmbar e a queda de 2020 anotada.
- **Comparação por períodos:** média anual pré-pandemia (2011–2019), pandemia (2020–2021) e pós-pandemia (2022–2025) — comparação exploratória, como sugere o `Sugestoes.md`.
- **Casos por sexo:** homens em destaque, mulheres como contexto.
- **Casos por UF (2001–2025):** uma UF em destaque (padrão: Mato Grosso), as demais em cinza, com rótulos diretos; ranking do último ano e tabela de variação vs 2019.
- **Limitações e dados:** notas de leitura (anos parciais, contagem ≠ incidência, falta de taxa por 100 mil) e download dos CSVs filtrados.

**Filtros (barra lateral):** período, UF em destaque e quais UFs aparecem.

Cores seguem a paleta do Elo e o `Sugestoes.md`: roxo para a série principal, cinza/lavanda para contexto, âmbar só para a pandemia, e títulos que dizem a conclusão do gráfico.
