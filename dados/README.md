# Dados

Todos os dados deste repositório são **públicos**. Os arquivos que ficam no GitHub são agregados
(contagens e porcentagens). Os microdados do SINAN, que têm um registro por caso, mas sem nome nem
documento, são baixados do DATASUS pelo script e ficam fora do repositório.

## Já incluídos

| Arquivo | Conteúdo | Fonte |
|---|---|---|
| `brutos/tabnet_hanseniase_brasil_sexo_2011-2026.csv` | Casos novos no Brasil por ano de diagnóstico e sexo, 2011–2026 | SINAN via TABNET/DATASUS — Ministério da Saúde |
| `brutos/tabnet_hanseniase_uf_2001-2026.csv` | Casos novos por ano de diagnóstico em AM, AP, MT, SP e RJ, 2001–2026 | SINAN via TABNET/DATASUS — Ministério da Saúde |
| `tratados/hanseniase_brasil_sexo.csv` | Mesmo conteúdo, limpo (UTF-8, só as linhas de dados) | gerado por `scripts/tratar_dados.py` |
| `tratados/hanseniase_uf.csv` | Mesmo conteúdo, limpo | gerado por `scripts/tratar_dados.py` |

Os arquivos em `brutos/` estão exatamente como saíram do TABNET (separador `;`, encoding Windows-1252).
Extração de julho de 2026. Segundo a nota do próprio TABNET, **2024, 2025 e 2026 são parciais** e
podem mudar, porque os municípios continuam digitando fichas depois do fechamento. 2026 fica fora
dos gráficos.

## Microdados do SINAN: abandono do tratamento

O script [`scripts/sinan_abandono.py`](../scripts/sinan_abandono.py) baixa os arquivos
`HANSBR14.dbc` a `HANSBR23.dbc` do FTP do DATASUS (`SINAN/DADOS/FINAIS`, um arquivo nacional por
ano, uns 20 MB no total) para `brutos/sinan/`, pasta que o `.gitignore` deixa fora do GitHub. Só
entram os **casos novos de residentes no Brasil** (254 mil, diagnóstico de 2014 a 2023).

| Arquivo | Conteúdo |
|---|---|
| `tratados/abandono_coortes.csv` | Cura, abandono, transferência, óbito e casos sem saída registrada nas coortes do Ministério da Saúde (ano de avaliação X: PB diagnosticados em X-1 e MB em X-2, sem erro de diagnóstico), para o Brasil e cada UF, de 2016 a 2024 |
| `tratados/abandono_tempos.csv` | Entre os casos novos que abandonaram (diagnóstico de 2014 a 2022): mediana de dias do início do tratamento ao último comparecimento, do último comparecimento ao registro do abandono, e doses supervisionadas recebidas |
| `tratados/abandono_perfil.csv` | % de abandono e razão de chances ajustada (regressão logística, abandono × cura) por sexo, idade, raça/cor, escolaridade, classificação, incapacidade no diagnóstico, modo de detecção e região |
| `tratados/abandono_municipios_mt.csv` | Casos novos e % de abandono por município de residência em Mato Grosso (diagnóstico de 2014 a 2022), com os nomes do IBGE |

Campos usados: data do diagnóstico, idade, sexo, raça/cor, escolaridade, UF e município de
residência, grau de incapacidade, classificação operacional (atual, se houver), modo de entrada e de
detecção, início do tratamento, último comparecimento, doses recebidas, data e tipo de saída.

Cuidados: até 2020 a escolaridade aparece com e sem zero à esquerda ("1" e "01"), e o script
normaliza. Quem foi transferido entra como "transferência", porque o desfecho na unidade de destino
fica em outro registro, sem identificador para juntar os dois.

## Previstos para as próximas etapas

| Base | Para quê | Onde |
|---|---|---|
| Estimativas populacionais do IBGE | Calcular a taxa de detecção por 100 mil habitantes, que permite comparar UFs | IBGE / DATASUS |
| CNES — Cadastro Nacional de Estabelecimentos de Saúde | Localizar as UBS que fazem o tratamento, para o paciente achar a mais próxima | DATASUS |

## Como regenerar

```bash
pip install -r requirements.txt
python scripts/tratar_dados.py

# microdados do SINAN (Python 3.12 ou 3.13; o pyreaddbc ainda não tem versão para o 3.14 no Windows)
pip install -r requirements-dados.txt
python scripts/sinan_abandono.py
```
