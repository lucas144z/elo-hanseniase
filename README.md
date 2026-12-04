<p align="center">
  <img src="identidade-visual/logo.svg" alt="Elo" width="360">
</p>

<h1 align="center">Elo - adesão ao tratamento da hanseníase</h1>

<p align="center">
  <b>FMU Tech Inovação · 1ª Edição · 2026.2</b><br>
  ODS 3 — Saúde e Bem-Estar · Apresentação final (banca de 07 e 08/12/2026)
</p>

<p align="center">
  <a href="https://elo-hanseniase-app.onrender.com"><img alt="Abrir o app do paciente" src="https://img.shields.io/badge/Abrir_o_app_do_paciente-5B2A86?style=for-the-badge"></a>
  <a href="https://elo-hanseniase-painel.onrender.com/equipe"><img alt="Abrir o painel da equipe" src="https://img.shields.io/badge/Abrir_o_painel_da_equipe-2E9E7A?style=for-the-badge"></a>
  <a href="https://elo-hanseniase-painel.onrender.com"><img alt="Abrir o painel epidemiológico" src="https://img.shields.io/badge/Abrir_o_painel_epidemiol%C3%B3gico-B9A3D6?style=for-the-badge"></a>
  <a href="https://elo-hanseniase-api.onrender.com/docs"><img alt="Documentação da API" src="https://img.shields.io/badge/Documenta%C3%A7%C3%A3o_da_API-2B2733?style=for-the-badge"></a>
</p>
<p align="center"><sub>Acesso de demonstração: app <code>ELO-001</code> · painel da equipe <code>EQ-001</code> · senha <code>EloTeste123!</code> (o primeiro acesso pode levar até 1 minuto para acordar o servidor)</sub></p>
<p align="center"><a href="https://github.com/lucas144z/elo-hanseniase/actions/workflows/testes.yml"><img alt="Testes" src="https://github.com/lucas144z/elo-hanseniase/actions/workflows/testes.yml/badge.svg"></a> <a href="LICENSE"><img alt="Licença: GPL v3" src="https://img.shields.io/badge/licen%C3%A7a-GPL%20v3-blue.svg"></a></p>

---

## Apresentação final

| | |
|---|---|
| **Slides** | [PDF](apresentacao/elo-apresentacao-final.pdf) · [PowerPoint](apresentacao/elo-apresentacao-final.pptx) |
| **Vídeo de demonstração** (2min43s) | https://youtu.be/IXeLBYDCylg |
| **Versão online** | [app do paciente](https://elo-hanseniase-app.onrender.com) · [painel da equipe](https://elo-hanseniase-painel.onrender.com/equipe) · [painel epidemiológico](https://elo-hanseniase-painel.onrender.com) |
| **Os números do problema** | [O abandono nos dados do SINAN](#o-abandono-nos-dados-do-sinan) |

---

## Sumário

**Solução (protótipo funcional)**
- [Versão online](#versão-online)
- [O que o protótipo faz](#o-que-o-protótipo-faz)
- [O abandono nos dados do SINAN](#o-abandono-nos-dados-do-sinan)
- [Evolução desde o Checkpoint 1](#evolução-desde-o-checkpoint-1)
- [Como executar](#como-executar)
- [Prints do protótipo](#prints-do-protótipo)
- [Vídeo de demonstração](#vídeo-de-demonstração)
- [Tecnologias utilizadas](#tecnologias-utilizadas)

**Proposta (Checkpoint 1)**
1. [Pitch](#1-pitch)
2. [O problema](#2-o-problema)
3. [Bases de dados](#3-bases-de-dados)
4. [Proposta de solução](#4-proposta-de-solução)
5. [Tecnologias e justificativa](#5-tecnologias-e-justificativa)
6. [Identidade visual](#6-identidade-visual)
7. [Cronograma](#7-cronograma)
8. [Integrantes](#8-integrantes)
9. [Estrutura do repositório](#9-estrutura-do-repositório)

**[Licença](#licença)**

---

# Solução (protótipo funcional)

## Versão online

| | Endereço | Acesso de demonstração |
|---|---|---|
| 📱 **App do paciente** (instalável no celular) | https://elo-hanseniase-app.onrender.com | `ELO-001` · senha `EloTeste123!` |
| 🩺 **Painel da equipe da UBS** (semáforo) | https://elo-hanseniase-painel.onrender.com/equipe | `EQ-001` · senha `EloTeste123!` |
| 📊 **Painel epidemiológico** | https://elo-hanseniase-painel.onrender.com | aberto |
| ⚙️ **API** (documentação Swagger) | https://elo-hanseniase-api.onrender.com/docs | |

<p>
  <img src="docs/qr-app.png" width="150" alt="QR code do app do paciente">
  <img src="docs/qr-painel-equipe.png" width="150" alt="QR code do painel da equipe">
</p>

*QR codes: app do paciente e painel da equipe.* Hospedado no plano gratuito do Render
([`render.yaml`](render.yaml)): cada parte dorme depois de 15 minutos sem uso e leva cerca de
1 minuto para acordar no primeiro acesso. Os dados de demonstração são recriados sempre que a API
reinicia, com as datas relativas ao dia de hoje.

## O que o protótipo faz

O protótipo executa o **fluxo principal do paciente**, de ponta a ponta e com dados gravados em banco:

1. **Entrada:** o paciente entra com o código e a senha que recebeu da UBS. A senha é guardada no banco
   só como hash Argon2id, nunca em texto puro.
2. **Hoje:** vê a dose do dia, quantos dias de tratamento já passaram e quando é a próxima dose
   supervisionada na UBS.
3. **"Tomei":** registra a dose em um toque. A API grava no banco, não duplica se o paciente tocar duas
   vezes e não aceita registrar um dia que ainda não chegou.
4. **Calendário:** o mês inteiro com a situação de cada dia: dose tomada, não registrada, hoje, futura e
   o dia da dose na UBS.
5. **Lembrete:** o paciente escolhe o horário e recebe o aviso "Elo — Já marcou o de hoje?", sem o nome
   da doença. Se ele já tocou em "Tomei", o aviso do dia não aparece. O app pode ser instalado no
   celular, com o ícone dos elos.

Do outro lado, a **equipe da UBS** acompanha esses registros no **painel do semáforo**:

6. **Entrada da equipe:** a enfermeira entra com o código da equipe e vê **só os pacientes da sua
   UBS**.
7. **Semáforo de adesão:** cada paciente aparece como 🔴 risco de abandono (7 dias ou mais sem
   registrar), 🟡 atenção (voltou a registrar hoje depois de dias sem registro, 2 a 6 dias sem
   registro, falta na dose da UBS ou menos de 80% das doses no último mês) ou 🟢 em dia, sempre com
   o motivo.
8. **Busca ativa:** os cartões mostram quem procurar primeiro, com a última dose, a adesão dos
   últimos 30 dias e a próxima dose na UBS. É assim que uma falta é percebida em dias, e não semanas
   depois na ficha de papel.
9. **Ao vivo:** o painel se atualiza sozinho a cada 5 segundos. Quando um paciente toca em "Tomei",
   aparece um aviso na tela da equipe e o semáforo muda na hora, sem recarregar a página.

E o **painel epidemiológico** mostra os casos novos de hanseníase no Brasil e por UF
(SINAN/TABNET), com filtros de período e de UF em destaque.

```
App do paciente (React)  ──pedidos HTTP──▶  API (FastAPI)  ──SQL──▶  Banco (PostgreSQL / SQLite)
                                              regras do tratamento
Painel da equipe (Streamlit) ─pedidos HTTP─▶  e do semáforo

Painel epidemiológico (Streamlit)  ──▶  dados públicos do SINAN/TABNET (dados/tratados)
```

Nem o app nem o painel da equipe acessam o banco diretamente: quem conhece as regras do tratamento
e do semáforo é a API. Os pacientes do
protótipo são **fictícios**, como previsto no Checkpoint 1 (LGPD).

## O abandono nos dados do SINAN

Para medir o problema que o Elo ataca, analisamos os **microdados do SINAN** (DATASUS): 254 mil
casos novos de hanseníase diagnosticados de 2014 a 2023, um registro por caso, sem identificação.
Script: [`scripts/sinan_abandono.py`](scripts/sinan_abandono.py); tabelas em
[`dados/tratados/`](dados/README.md#microdados-do-sinan-abandono-do-tratamento).

<img src="docs/graficos/abandono_coortes.png" width="780" alt="Abandono do tratamento nas coortes, Brasil e Mato Grosso, 2016 a 2024">

- **Em Mato Grosso, 10,1% dos casos novos abandonaram o tratamento** (coorte avaliada em 2024),
  contra 7,2% no Brasil. Nos tratamentos feitos durante a pandemia, o abandono chegou a 11,6% em MT e
  a 8,8% no Brasil.
- A cura ficou em **76% no Brasil e 70% em Mato Grosso**, abaixo dos 90% que o Ministério da Saúde
  considera bom.

<img src="docs/graficos/abandono_tempo.png" width="780" alt="Linha do tempo: o paciente some no 4º mês e o abandono só é registrado 6 meses depois">

- Quem abandona para de ir à unidade, em mediana, **4 meses** depois de começar o tratamento, tendo
  tomado 3 das 6 doses supervisionadas (PB) ou 5 das 12 (MB).
- O abandono só é registrado no sistema, em mediana, **6 meses depois** do último comparecimento. É
  esse intervalo que o semáforo do Elo encurta: o paciente fica amarelo com 2 dias sem registro e
  vermelho com 7.

<img src="docs/graficos/abandono_perfil.png" width="780" alt="Razões de chances de abandono por idade, modo de detecção, região, raça/cor, classificação, escolaridade e incapacidade">

- Na regressão logística (abandono × cura, 194 mil casos novos de 2014 a 2022), **jovens de 15 a 29
  anos têm 2,1 vezes a chance de abandonar** de quem tem 45 a 59. Também abandonam mais: quem foi
  encontrado por exame de contatos (1,7 vez, provavelmente porque ainda não sente quase nada), quem
  mora no Centro-Oeste (1,4 vez em relação ao Sudeste), quem tem a forma MB, de tratamento mais longo
  (1,3 vez), e quem não tem escolaridade (1,3 vez). Sexo não fez diferença depois do ajuste.
- Isso orienta o produto: o paciente que o Elo acompanha (adulto em idade produtiva, com 6 a 12
  meses de tratamento pela frente) é justamente o que mais abandona.

**Como calculamos:** coortes do Ministério da Saúde (no ano de avaliação X entram os casos
paucibacilares diagnosticados em X-1 e os multibacilares em X-2), só casos novos de residentes, sem
os casos de erro de diagnóstico. **Limitações:** quem foi transferido entra como "transferência",
porque o desfecho na unidade de destino fica em outro registro, sem identificador para juntar os
dois; por isso nossos números podem diferir um pouco do indicador oficial. A regressão mostra
associação, não causa.

## Evolução desde o Checkpoint 1

| Na proposta (Checkpoint 1) | Na solução atual |
|---|---|
| Calendário montado a partir do esquema de 6 ou 12 meses | ✅ A API calcula o calendário seguindo a cartela da PQT-U: dose supervisionada a cada 28 dias e doses diárias entre elas (168 doses no esquema PB, 336 no MB) |
| Registro da dose em um toque | ✅ Botão "Tomei" grava a dose no banco, com as regras de não duplicar e não registrar dia futuro |
| API + banco relacional | ✅ FastAPI com 6 rotas documentadas no Swagger e banco em 3ª forma normal (`ubs`, `profissional`, `paciente`, `tratamento`, `dose`), com DER, dicionário de dados e justificativa das formas normais em [`docs/modelagem/`](docs/modelagem/README.md) |
| PostgreSQL | ✅ Roda em PostgreSQL; quem só quer testar usa SQLite, sem instalar nada (o SQLAlchemy troca o banco por uma variável de ambiente) |
| Acesso separado por usuário (JWT) | ✅ Login com código e senha para o paciente e para a equipe; a senha fica guardada como hash Argon2id ([`docs/modelagem/seguranca-senhas.md`](docs/modelagem/seguranca-senhas.md)) e a sessão é um token JWT válido por 12 horas, que guarda o papel de quem entrou: o token do paciente não abre o painel da equipe |
| Pacientes fictícios | ✅ 3 UBS (MT, MA e PA, estados com mais casos), uma equipe por UBS e 8 pacientes com perfis diferentes: em dia, irregular, começando, perto do fim e um em **possível abandono**, que aparece em vermelho no semáforo |
| Discrição: nada de nome da doença no celular | ✅ Nenhuma tela do app cita a doença; a marca é só "Elo". A mensagem do lembrete ficou mais discreta: de "Hora do seu cuidado 💜" para **"Já marcou o de hoje?"** |
| Painel epidemiológico com dados do SINAN | ✅ Números de destaque, série nacional com a pandemia marcada, comparação pré/durante/pós-pandemia, casos por sexo, casos por UF com Mato Grosso em destaque, ranking e notas de limitação, seguindo as sugestões do [`Sugestoes.md`](Sugestoes.md) |
| App instalável (PWA) e lembretes discretos | ✅ App instalável com ícone neutro (os elos, sem cruz) e aviso diário no horário escolhido, cancelado quando o paciente toca em "Tomei". O aviso com o app **fechado** ainda depende do navegador; o envio garantido por Web Push fica para a banca |
| Painel da equipe da UBS com semáforo de adesão | ✅ Página "Equipe da UBS" no Streamlit: contagem por cor, cartões de busca ativa e tabela com todos os pacientes, atualizada sozinha a cada 5 segundos. A regra do semáforo fica na API ([`api/semaforo.py`](api/semaforo.py)) e cada equipe vê só a própria UBS |
| Hospedagem gratuita para a banca acessar | ✅ Banco, API, app e painéis publicados no Render a partir do [`render.yaml`](render.yaml), com HTTPS: o app instala no celular pelo QR code (veja [Versão online](#versão-online)) |
| Microdados do SINAN para medir cura e abandono | ✅ 254 mil casos novos de 2014 a 2023: abandono nas coortes do Ministério (Brasil, UFs e municípios de MT), tempo até o abandono ser registrado e perfil de quem abandona ([`scripts/sinan_abandono.py`](scripts/sinan_abandono.py)) |
| Alertas de sintomas, contatos da casa | ⏳ Próximos passos |

**Decisões tomadas durante o desenvolvimento**

- **Nada calculável fica guardado no banco.** O tipo de cada dose (em casa ou na UBS), a data de fim e o
  total de doses saem do esquema e da data de início. Isso mantém o banco em 3FN e evita que ele se
  contradiga.
- **Dados fictícios relativos à data de hoje.** O script `api/seed.py` cria os pacientes com datas
  contadas a partir do dia em que é executado, então a demonstração sempre mostra um tratamento em
  andamento.
- **Quem volta a registrar sai do vermelho, mas não vai direto para o verde.** As faltas só contam
  até ontem (a dose de hoje ainda pode ser registrada), mas o registro de hoje conta a favor: a
  paciente que estava 15 dias sem registrar e tocou em "Tomei" passa para o amarelo, com o motivo
  "voltou a registrar hoje", porque a equipe ainda precisa entender por que ela parou.
- **Simplificação assumida:** o protótipo considera que todas as doses supervisionadas acontecem no
  prazo. Na prática o paciente pode atrasar (o limite é 9 meses no PB e 18 no MB); recalcular o
  calendário a partir da data real da dose na UBS é a evolução prevista.

## Como executar

**Pré-requisitos:** [Git](https://git-scm.com), [Python 3.11+](https://www.python.org) e
[Node.js](https://nodejs.org) (versão LTS).

**Instalação** (uma vez só):

```bash
git clone https://github.com/lucas144z/elo-hanseniase.git
cd elo-hanseniase
python -m pip install -r requirements.txt
cd app
npm install
cd ..
```

**Para rodar**, abra um terminal para cada parte, todos na pasta `elo-hanseniase`:

| Terminal | Comandos | Abrir no navegador |
|---|---|---|
| 1. API | `python -m api.seed` (cria o banco com os pacientes fictícios)<br>`python -m uvicorn api.main:app --reload` | http://localhost:8000/docs |
| 2. App do paciente | `cd app`<br>`npm run dev` | http://localhost:5173 |
| 3. Painel epidemiológico | `streamlit run painel/app.py` | http://localhost:8501 |

No app, entre com o código **`ELO-001`** e a senha **`EloTeste123!`**. Os 8 pacientes de demonstração
(`ELO-001` a `ELO-008`) usam a mesma senha; o `ELO-003` é o paciente que parou de registrar as doses.

No painel, a página **Equipe da UBS** (menu lateral) usa a API: entre com **`EQ-001`** e a mesma senha
para ver o semáforo da UBS Jardim das Flores, onde estão o `ELO-001` e o `ELO-003`.
A API precisa estar rodando antes do app; se não estiver, o app avisa "Sem conexão com o servidor".

**Testes automáticos:** `python -m pip install -r requirements-dev.txt` e depois `python -m pytest`.
São 34 testes das regras do calendário e do semáforo e das rotas da API, incluindo o roteiro da
demonstração (paciente em risco de abandono toca em "Tomei" e sai do vermelho). O GitHub Actions roda
os mesmos testes e o build do app a cada push ([`.github/workflows/testes.yml`](.github/workflows/testes.yml)).

**Versão online:** o arquivo [`render.yaml`](render.yaml) publica banco, API, app e painel no
Render (plano gratuito) de uma vez: render.com → New → Blueprint → este repositório.
Antes de apresentar, `python scripts/acordar_online.py --manter 10` acorda a API e os painéis,
confere o login e mostra o semáforo; com `--reiniciar`, recria os dados fictícios (o `ELO-003` volta
ao vermelho depois dos ensaios).

Sem configuração, a API usa SQLite (arquivo `api/elo.db`). Para usar PostgreSQL, veja
[`api/README.md`](api/README.md). Detalhes de cada parte: [`api/`](api/README.md),
[`app/`](app/README.md) e [`painel/`](painel/README.md).

## Prints do protótipo

<table>
  <tr>
    <td align="center"><img src="docs/prints/01-entrada.png" width="165"><br>Entrada</td>
    <td align="center"><img src="docs/prints/02-hoje.png" width="165"><br>Hoje</td>
    <td align="center"><img src="docs/prints/03-dose-registrada.png" width="165"><br>Depois do "Tomei"</td>
    <td align="center"><img src="docs/prints/04-calendario.png" width="165"><br>Calendário</td>
    <td align="center"><img src="docs/prints/05-lembrete-config.png" width="165"><br>Lembrete</td>
  </tr>
</table>

**API documentada automaticamente (Swagger)**

<img src="docs/prints/08-api.png" width="780">

**Painel da equipe da UBS: semáforo de adesão**

<img src="docs/prints/11-equipe-semaforo.png" width="780">

**Painel epidemiológico**

<img src="docs/prints/09-painel-brasil.png" width="780">

<img src="docs/prints/10-painel-uf.png" width="780">

## Vídeo de demonstração

🎬 **[Assista à demonstração do protótipo](https://youtu.be/IXeLBYDCylg)**

## Tecnologias utilizadas

| Camada | Tecnologia |
|---|---|
| App do paciente | React 18 + Vite 5, PWA com `vite-plugin-pwa` (Workbox) |
| Lembretes | Notifications API + service worker, com *periodic background sync* onde o navegador oferece |
| API | Python + FastAPI + Uvicorn, validação com Pydantic |
| Banco de dados | PostgreSQL (SQLite para testes locais), acessado com SQLAlchemy 2 |
| Autenticação | JWT (PyJWT) para a sessão e Argon2id (`argon2-cffi`) para as senhas |
| Painéis (equipe da UBS e epidemiológico) | Streamlit + Plotly + pandas; o da equipe consome a API com `requests` |
| Dados | SINAN/TABNET (DATASUS), públicos e agregados, e microdados do SINAN lidos com `pyreaddbc` e `dbfread` |
| Análise | pandas e regressão logística com `statsmodels` |
| Testes | pytest + `TestClient` do FastAPI, rodando no GitHub Actions a cada push |
| Versionamento | Git + GitHub |

Do que foi planejado no Checkpoint 1, ainda não entraram: Web Push (aviso garantido com o app fechado),
Alembic (migrações) e Docker Compose. Eles ficam como próximos passos. Os microdados do SINAN
entraram, lidos com `pyreaddbc` em vez do PySUS.

---

# Proposta (Checkpoint 1)

## 1. Pitch

A hanseníase tem cura, o remédio é gratuito no SUS e mesmo assim o Brasil registrou cerca de
**500 mil casos novos entre 2011 e 2025** — é o segundo país do mundo em número de casos, atrás
apenas da Índia. O problema não está no remédio, e sim no caminho: são de 6 a 12 meses de
tratamento, com uma dose mensal tomada na unidade de saúde e doses diárias em casa, por pessoas
que muitas vezes escondem o diagnóstico por medo do preconceito. Quem para no meio continua
transmitindo e pode ficar com sequelas permanentes. O **Elo** é um app discreto que acompanha o
paciente dose a dose e avisa a equipe da UBS quando alguém começa a se afastar, antes que a falta
vire abandono. Diferente dos apps genéricos de lembrete de remédio, ele foi desenhado para o
esquema da hanseníase (dose supervisionada + doses diárias, exame dos contatos, sinais de reação)
e liga o paciente ao serviço de saúde, em vez de deixá-lo sozinho com um alarme no celular.

## 2. O problema

### Qual problema queremos resolver

**O abandono e a irregularidade no tratamento da hanseníase.**

A hanseníase é uma doença infecciosa crônica, causada pelo *Mycobacterium leprae*, que atinge pele
e nervos. O tratamento padrão no SUS é a poliquimioterapia única (PQT-U): **6 meses** para os
casos paucibacilares e **12 meses** para os multibacilares, combinando uma dose mensal
supervisionada na Unidade Básica de Saúde (UBS) com doses diárias tomadas em casa.

Um tratamento tão longo tem vários pontos de ruptura:

- **Esquecimento** das doses diárias ao longo de meses, principalmente depois que os sintomas melhoram;
- **Falta à dose mensal supervisionada**, que a equipe muitas vezes só percebe semanas depois;
- **Estigma**: muitos pacientes não contam o diagnóstico nem para a família, e um lembrete com o nome
  da doença na tela do celular já é um risco;
- **Reações hansênicas** (inflamações que podem surgir durante ou depois do tratamento), que o
  paciente confunde com piora e por isso desiste;
- **Contatos não examinados**: quem mora com o paciente precisa ser avaliado, e isso costuma se perder.

Paciente que interrompe o tratamento continua transmitindo a doença e corre risco de incapacidade
física permanente. A proporção de cura e de abandono é um dos indicadores que o Ministério da Saúde
usa para medir a qualidade do controle da hanseníase.

### O que os dados mostram

![Casos novos de hanseníase no Brasil](docs/graficos/casos_brasil.png)

- Entre 2011 e 2025 foram cerca de **499 mil casos novos** no Brasil, **56,7% em homens**.
- Em 2020 os diagnósticos caíram **35%** em relação a 2019. Isso não significa menos doença: na
  pandemia as unidades atenderam menos e os casos deixaram de ser descobertos. Esses pacientes estão
  chegando agora, muitas vezes já com sequelas.
- Desde 2023 o país voltou ao patamar de **30 mil casos por ano**.

![Casos por UF](docs/graficos/casos_uf.png)

- **Mato Grosso** registrou **6.293 casos em 2025**, mais que o dobro de São Paulo, Rio de Janeiro,
  Amazonas e Amapá **somados** (2.991). A doença se concentra nas regiões Centro-Oeste, Norte e
  Nordeste, onde a distância até a UBS e a internet instável tornam o acompanhamento mais difícil.

### Público e contexto

| Quem | Contexto |
|---|---|
| **Pacientes em tratamento** (público principal) | Adultos, em maioria homens em idade produtiva, com 6 a 12 meses de tratamento pela frente; parte deles com baixa escolaridade e acesso irregular à internet |
| **Equipes da Atenção Básica** (UBS / Estratégia Saúde da Família) | Enfermeiros e agentes comunitários que acompanham vários pacientes e hoje controlam faltas em ficha de papel ou planilha |
| **Familiares e contatos** | Pessoas que moram com o paciente e precisam ser examinadas |
| **Gestão municipal de saúde** | Precisa enxergar onde estão os casos e onde o abandono é maior |

**Recorte do projeto:** o protótipo será pensado para uma UBS de um município hiperendêmico, com
Mato Grosso como cenário de referência, já que é o estado com mais casos entre os analisados.

## 3. Bases de dados

Todas públicas, reais e agregadas — detalhes em [`dados/README.md`](dados/README.md).

| Base | Situação | Uso |
|---|---|---|
| **SINAN — Hanseníase (TABNET/DATASUS)**, casos novos por ano e sexo, Brasil, 2011–2026 | ✅ No repositório | Dimensionar o problema e mostrar a tendência |
| **SINAN — Hanseníase (TABNET/DATASUS)**, casos novos por UF (AM, AP, MT, SP, RJ), 2001–2026 | ✅ No repositório | Escolher o recorte geográfico |
| **Microdados do SINAN — Hanseníase** (DATASUS), casos de 2014 a 2023 | ✅ Analisados ([`scripts/sinan_abandono.py`](scripts/sinan_abandono.py)) | Cura e abandono por UF e por município de MT, tempo até o abandono e perfil de quem abandona: a linha de base que o Elo quer melhorar |
| **Estimativas populacionais do IBGE** | Próxima etapa | Taxa de detecção por 100 mil habitantes |
| **CNES** (Cadastro Nacional de Estabelecimentos de Saúde) | Próxima etapa | Localizar as UBS que tratam hanseníase |

> Dados reais de pacientes são sensíveis (LGPD, art. 11). O protótipo usará **pacientes fictícios**
> e os dados públicos acima, que são agregados e não identificam ninguém.

## 4. Proposta de solução

O Elo tem três partes que conversam entre si:

### 📱 App do paciente
- **Calendário do tratamento** montado a partir do esquema (6 ou 12 meses): mostra a próxima dose
  supervisionada e marca as doses diárias;
- **Lembretes discretos**: a notificação diz "Hora do seu cuidado 💜", nunca o nome da doença; o app
  pode ter ícone e nome neutros na tela inicial;
- **Registro em um toque** da dose tomada, com ícones grandes e opção de áudio, para quem tem
  dificuldade de leitura;
- **"Estou sentindo algo"**: registro rápido de sintomas (dor nos nervos, manchas inflamadas, febre)
  que avisa a equipe e explica que reação não é falha do remédio;
- **Contatos da casa**: lembra o paciente de levar quem mora com ele para ser examinado;
- **Funciona offline** e sincroniza quando houver sinal.

### 🩺 Painel da equipe da UBS
- Lista dos pacientes com semáforo de adesão: 🟢 em dia · 🟡 atrasou dose ou faltou à supervisionada · 🔴 risco de abandono;
- Prioriza a **busca ativa** do agente comunitário: quem visitar primeiro;
- Controle dos contatos examinados e das reações relatadas.

### 📊 Painel epidemiológico público
- Casos, taxa de detecção, cura e abandono por UF e município, a partir dos dados do SINAN e do IBGE;
- Mostra para a gestão onde o abandono é maior e onde o Elo faria mais diferença.

**Como isso ataca o problema:** o abandono raramente acontece de uma vez; começa com uma dose
esquecida, depois uma consulta perdida. O Elo transforma esses sinais pequenos em informação que a
equipe vê na hora, e não semanas depois na ficha de papel.

## 5. Tecnologias e justificativa

| Camada | Tecnologia | Por que escolhemos |
|---|---|---|
| App do paciente | **PWA** com **React + Vite** (`vite-plugin-pwa`) | Instala pelo navegador, sem loja de apps e sem ocupar muita memória em celulares simples. O *service worker* permite usar **offline**, essencial em áreas com sinal fraco. Um único código serve Android e iPhone |
| Notificações | **Web Push API** + Notifications API | Lembretes mesmo com o app fechado, sem depender de SMS pago. (No iPhone exige adicionar o app à tela inicial — será orientado no primeiro acesso) |
| Back-end / API | **Python + FastAPI** | Rápido de desenvolver, gera a documentação da API sozinho (Swagger) e valida os dados com Pydantic. É a mesma linguagem do tratamento de dados e dos painéis, então o grupo trabalha com uma linguagem só fora do app |
| Banco de dados | **PostgreSQL** | Relacional, gratuito e robusto: paciente → tratamento → doses → contatos é um modelo naturalmente relacional. Também guarda as tabelas agregadas do SINAN para o painel |
| ORM / migrações | **SQLAlchemy + Alembic** | Versiona a estrutura do banco junto com o código |
| Tratamento de dados | **pandas** + **PySUS** | pandas para limpar as extrações do TABNET (já usado em `scripts/tratar_dados.py`); PySUS baixa os microdados do SINAN direto do DATASUS |
| Painéis (equipe e epidemiológico) | **Streamlit + Plotly** | Painel interativo escrito só em Python, sem precisar de outro front-end — cabe no prazo do semestre |
| Autenticação | **JWT** + **Argon2id** | O JWT mantém a sessão e o banco armazena hashes de senha com salt, nunca senhas em texto puro; veja [`docs/modelagem/seguranca-senhas.md`](docs/modelagem/seguranca-senhas.md) |
| Ambiente e deploy | **Docker Compose**; Render / Streamlit Community Cloud | Todo o grupo roda o mesmo ambiente; hospedagem gratuita para a banca acessar |
| Versionamento | **Git + GitHub** | Histórico do projeto e participação de cada integrante |

**Viabilidade:** o escopo foi fatiado para caber no semestre. No Checkpoint 2 entram o app com
calendário, lembrete e registro de dose, a API com banco e o painel epidemiológico; o painel da
equipe com o semáforo de risco fecha a versão da banca final.

## 6. Identidade visual

Detalhes e justificativas em [`identidade-visual/`](identidade-visual/README.md).

<img src="identidade-visual/paleta.svg" alt="Paleta de cores" width="720">

- **Logo:** dois elos entrelaçados — paciente (roxo) e equipe de saúde (verde) — que não podem se
  soltar até o fim do tratamento. Slogan: *cuidado que não se rompe*.
- **Paleta:** Roxo Janeiro `#5B2A86` (referência ao Janeiro Roxo, mês de combate à hanseníase),
  Lavanda `#B9A3D6`, Verde Cuidado `#2E9E7A`, Âmbar Alerta `#E8A33D`, Grafite `#2B2733` e Névoa `#F6F3FA`.
  Sem vermelho: dose atrasada pede lembrete, não alarme.
- **Tipografia:** **Poppins** nos títulos e **Inter** no texto e na interface (Google Fonts).

## 7. Cronograma

| Etapa | Data | Entrega |
|---|---|---|
| ✅ Checkpoint 1 — Ideação | 19/10 a 23/10 | Problema, dados, proposta, identidade visual e pitch (este README) |
| ✅ Checkpoint 2 — Protótipo | 09/11 a 27/11 (prazo adiado) | App do paciente (calendário e registro de dose), API + banco em 3FN, painel epidemiológico com dados do SINAN |
| Apresentação final — Banca | 07 e 08/12 | ✅ Lembretes e PWA instalável, ✅ painel da equipe com semáforo de adesão, ✅ versão online; demonstração ao vivo |

## 8. Integrantes

| Nome | Curso | RA | GitHub |
|---|---|---|---|
| Lucas Felipe do Carmo | Ciência de Dados | 2026106782 | [@lucas144z](https://github.com/lucas144z) |
| Renato Guedes da Fonseca | Ciência de Dados | 2026105211 | [@Renatoguds](https://github.com/Renatoguds) |
| Fernando Diógenes Alves Santos | Ciência de Dados | 2025207116 | [@fdiogenesalvesfdas-ship-it](https://github.com/fdiogenesalvesfdas-ship-it) |
| Rodrigo Lemos Poletti | Ciência de Dados | 2026101309 | [@salameco](https://github.com/salameco) |
| Christian Tomaz Batista | Ciência de Dados | 2026100216 | [@iChrris](https://github.com/iChrris) |
| Vinícius Santos Paes | Ciência de Dados | 2026105249 | [@vinipaes-mad4ru](https://github.com/vinipaes-mad4ru) |

## 9. Estrutura do repositório

```
elo-hanseniase/
├── README.md                 ← este arquivo
├── LICENSE                   ← licença GPL-3.0
├── render.yaml               ← publicação da versão online no Render
├── api/                      ← API em FastAPI: rotas, regras do tratamento, banco e dados fictícios
├── app/                      ← app do paciente (PWA em React + Vite)
├── painel/                   ← painéis em Streamlit: equipe da UBS (semáforo) e epidemiológico
├── dados/
│   ├── README.md             ← fontes e notas sobre os dados
│   ├── brutos/               ← extrações originais do TABNET
│   └── tratados/             ← CSVs limpos
├── docs/
│   ├── graficos/             ← gráficos do Checkpoint 1
│   ├── modelagem/            ← modelagem do banco
│   └── prints/               ← prints do protótipo
├── identidade-visual/        ← logo, paleta e tipografia
├── scripts/
│   ├── tratar_dados.py       ← limpa os dados do TABNET e gera os gráficos
│   ├── sinan_abandono.py     ← microdados do SINAN: abandono, tempos e perfil
│   └── acordar_online.py     ← acorda a versão online antes de apresentar
├── tests/                    ← testes automáticos (pytest)
├── .github/workflows/        ← GitHub Actions: testes e build do app a cada push
├── requirements.txt
├── requirements-dev.txt      ← requirements.txt + o que os testes usam
└── requirements-dados.txt    ← o que a análise dos microdados usa
```

---

## Licença

Copyright (C) 2026 Christian Tomaz Batista, Fernando Diógenes Alves Santos, Lucas Felipe do Carmo,
Renato Guedes da Fonseca, Rodrigo Lemos Poletti e Vinícius Santos Paes (equipe Elo).

O Elo é software livre, distribuído sob a [GNU General Public License v3.0](LICENSE). Na prática,
qualquer um pode usar, estudar, modificar e redistribuir o projeto, desde que mantenha o crédito da
equipe; e quem distribuir uma versão modificada precisa abrir o código dela sob a mesma licença. O
texto que vale juridicamente é o do arquivo [LICENSE](LICENSE).

Os dados de [`dados/`](dados/README.md) são públicos, do SINAN/TABNET (Ministério da Saúde), e não
fazem parte desta licença.

---

<sub>Projeto acadêmico — FMU Tech Inovação 2026.2. Dados: SINAN/TABNET, Ministério da Saúde.</sub>
