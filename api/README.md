# API do Elo

FastAPI + SQLAlchemy. Guarda pacientes, tratamentos e doses e calcula o calendário do tratamento.

## Como rodar

Todos os comandos são rodados **da raiz do repositório**.

```bash
python -m pip install -r requirements.txt
python -m api.seed                       # cria o banco com dados fictícios
python -m uvicorn api.main:app --reload  # sobe a API em http://localhost:8000
```

Se o editor continuar sinalizando `argon2` como import ausente, selecione nele o mesmo interpretador
Python em que o comando acima instalou as dependências. O pacote se chama `argon2-cffi`, mas o
import no código é `argon2`.

Abra **http://localhost:8000/docs** para ver e testar as rotas no navegador.

Dados de demonstração: pacientes `ELO-001` a `ELO-008` e equipes `EQ-001` a `EQ-003` (uma por
UBS), todos com a senha `EloTeste123!`.
Os nomes e registros são fictícios. O seed recria o banco, portanto use somente em ambiente
de demonstração.

## Usar PostgreSQL (opcional)

Sem configurar nada, a API usa SQLite (`api/elo.db`). Para usar PostgreSQL:

1. Crie um banco vazio chamado `elo` (pgAdmin: Databases → Create → Database).
2. Crie o arquivo `api/.env` (ele não vai para o GitHub) com:
   ```
   DATABASE_URL=postgresql+psycopg2://postgres:SUA_SENHA@localhost:5432/elo
   ```
3. Rode `python -m api.seed` e suba a API normalmente. As tabelas aparecem no pgAdmin em
   `elo → Schemas → public → Tables`.

## Rotas

| Rota | O que faz |
|---|---|
| `POST /login` | recebe `{"codigo": "ELO-001", "senha": "..."}` e devolve o token (JWT) |
| `GET /tratamento` | resumo do tratamento: dia atual, doses tomadas, próxima dose na UBS |
| `GET /doses?mes=AAAA-MM` | cada dia do mês com o tipo (diária ou supervisionada) e o status |
| `POST /doses` | registra a dose de hoje (não duplica se já estiver registrada) |
| `POST /equipe/login` | login da equipe da UBS (`{"codigo": "EQ-001", "senha": "..."}`) |
| `GET /equipe/pacientes` | semáforo de adesão dos pacientes da UBS do profissional, do mais urgente ao em dia |
| `POST /demo/reiniciar` | só na versão de demonstração (`ELO_DEMO=1`): recria os dados fictícios; exige o login da equipe |

As rotas de tratamento, doses e equipe exigem o cabeçalho `Authorization: Bearer <token>`. O token
guarda o papel de quem entrou: o do paciente não abre as rotas da equipe, e o da equipe não abre as
do paciente.

A rota `/demo/reiniciar` só é criada quando a variável `ELO_DEMO` vale `1` (ligada no
`render.yaml`). Ela serve para o `ELO-003` voltar ao vermelho depois dos ensaios:
`python scripts/acordar_online.py --reiniciar`. Num uso real, sem essa variável, a rota não existe.

## Testes

Da raiz do repositório:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest
```

Os testes ficam em [`tests/`](../tests/) e usam um banco SQLite temporário, sem tocar no
`api/elo.db`. Cobrem as regras do calendário e do semáforo e todas as rotas, incluindo o roteiro da
demonstração: o `ELO-003` registra a dose e sai do vermelho no painel da equipe.

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `main.py` | rotas |
| `calendario.py` | regras do tratamento (supervisionada a cada 28 dias, status de cada dia) |
| `semaforo.py` | regra do semáforo de adesão (vermelho, amarelo, verde, concluído) |
| `models.py` | tabelas: `ubs`, `profissional`, `paciente`, `tratamento`, `dose` |
| `schemas.py` | formato dos dados que entram e saem |
| `auth.py`, `senhas.py` | sessão JWT e hash Argon2id das senhas |
| `database.py` | conexão (SQLite por padrão; PostgreSQL com a variável `DATABASE_URL`) |
| `seed.py` | dados fictícios |
