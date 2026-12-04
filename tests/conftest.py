"""Configuração dos testes.

Os testes usam um banco SQLite temporário, separado do banco de desenvolvimento (api/elo.db).
As variáveis precisam ser definidas antes de importar a API, porque a conexão é criada no import.
"""
import os
import tempfile
from pathlib import Path

PASTA_DO_TESTE = Path(tempfile.mkdtemp(prefix="elo-testes-"))
os.environ["DATABASE_URL"] = f"sqlite:///{(PASTA_DO_TESTE / 'teste.db').as_posix()}"
os.environ["ELO_DEMO"] = "1"  # liga a rota /demo/reiniciar
os.environ["ELO_SEGREDO"] = "segredo-dos-testes-com-mais-de-32-bytes"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from api import seed  # noqa: E402
from api.main import app  # noqa: E402

SENHA = "EloTeste123!"


@pytest.fixture
def cliente():
    """API com o banco recriado: cada teste começa com os mesmos pacientes fictícios."""
    seed.main()
    with TestClient(app) as c:
        yield c


def entrar(cliente: TestClient, codigo: str) -> dict:
    """Faz o login (paciente ELO-xxx ou equipe EQ-xxx) e devolve o cabeçalho com o token."""
    rota = "/equipe/login" if codigo.startswith("EQ-") else "/login"
    r = cliente.post(rota, json={"codigo": codigo, "senha": SENHA})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}
