"""Rotas da API com o banco de demonstração (api/seed.py)."""
from datetime import date, timedelta

from api import calendario as cal

from conftest import SENHA, entrar


def semaforo_de(cliente, cabecalho_equipe: dict, codigo: str) -> dict:
    r = cliente.get("/equipe/pacientes", headers=cabecalho_equipe)
    assert r.status_code == 200, r.text
    return next(p for p in r.json()["pacientes"] if p["codigo"] == codigo)


# ----------------------------------------------------------------------------- acesso
def test_login_do_paciente(cliente):
    r = cliente.post("/login", json={"codigo": "elo-001", "senha": SENHA})  # aceita minúsculas
    assert r.status_code == 200
    assert r.json()["nome"] == "Maria Aparecida"


def test_senha_errada_nao_entra(cliente):
    r = cliente.post("/login", json={"codigo": "ELO-001", "senha": "errada"})
    assert r.status_code == 401


def test_rotas_do_paciente_exigem_login(cliente):
    assert cliente.get("/tratamento").status_code == 401


def test_token_do_paciente_nao_abre_o_painel_da_equipe(cliente):
    r = cliente.get("/equipe/pacientes", headers=entrar(cliente, "ELO-001"))
    assert r.status_code == 401


def test_token_da_equipe_nao_abre_as_rotas_do_paciente(cliente):
    r = cliente.get("/tratamento", headers=entrar(cliente, "EQ-001"))
    assert r.status_code == 401


# ----------------------------------------------------------------------------- paciente
def test_resumo_do_tratamento(cliente):
    r = cliente.get("/tratamento", headers=entrar(cliente, "ELO-001"))
    assert r.status_code == 200
    t = r.json()
    assert t["esquema"] == "MB" and t["doses_total"] == 336
    assert t["tomou_hoje"] is False  # o seed deixa a dose de hoje em aberto
    assert t["ubs"] == "UBS Jardim das Flores"


def test_tomei_registra_a_dose_uma_vez_so(cliente):
    cabecalho = entrar(cliente, "ELO-001")
    antes = cliente.get("/tratamento", headers=cabecalho).json()["doses_tomadas"]

    primeira = cliente.post("/doses", headers=cabecalho)
    segunda = cliente.post("/doses", headers=cabecalho)  # toque duplo

    assert primeira.status_code == 201
    assert segunda.status_code == 200
    depois = cliente.get("/tratamento", headers=cabecalho).json()
    assert depois["tomou_hoje"] is True
    assert depois["doses_tomadas"] == antes + 1


def test_nao_registra_dia_que_ainda_nao_chegou(cliente):
    amanha = (cal.hoje() + timedelta(days=1)).isoformat()
    r = cliente.post("/doses", headers=entrar(cliente, "ELO-001"), json={"data": amanha})
    assert r.status_code == 422


def test_nao_registra_dia_fora_do_tratamento(cliente):
    cabecalho = entrar(cliente, "ELO-001")
    inicio = cliente.get("/tratamento", headers=cabecalho).json()["data_inicio"]
    vespera = (date.fromisoformat(inicio) - timedelta(days=1)).isoformat()
    r = cliente.post("/doses", headers=cabecalho, json={"data": vespera})
    assert r.status_code == 422


def test_calendario_do_mes(cliente):
    mes = cal.hoje().strftime("%Y-%m")
    r = cliente.get("/doses", params={"mes": mes}, headers=entrar(cliente, "ELO-001"))
    assert r.status_code == 200
    hoje = next(d for d in r.json() if d["data"] == cal.hoje().isoformat())
    assert hoje["status"] == "hoje"


# ----------------------------------------------------------------------------- equipe
def test_cada_equipe_ve_so_a_propria_ubs(cliente):
    esperado = {
        "EQ-001": {"ELO-001", "ELO-002", "ELO-003", "ELO-005", "ELO-008"},
        "EQ-002": {"ELO-006"},
        "EQ-003": {"ELO-004", "ELO-007"},
    }
    for equipe, codigos in esperado.items():
        r = cliente.get("/equipe/pacientes", headers=entrar(cliente, equipe))
        assert {p["codigo"] for p in r.json()["pacientes"]} == codigos


def test_o_mais_urgente_aparece_primeiro(cliente):
    r = cliente.get("/equipe/pacientes", headers=entrar(cliente, "EQ-001"))
    primeiro = r.json()["pacientes"][0]
    assert (primeiro["codigo"], primeiro["semaforo"]) == ("ELO-003", "vermelho")


def test_demonstracao_ao_vivo_paciente_registra_e_sai_do_vermelho(cliente):
    """O roteiro da banca: ELO-003 (15 dias sem registrar) toca em "Tomei" e o painel muda."""
    equipe = entrar(cliente, "EQ-001")
    antes = semaforo_de(cliente, equipe, "ELO-003")
    assert antes["semaforo"] == "vermelho"
    assert antes["motivo"] == "15 dias seguidos sem registrar a dose"

    assert cliente.post("/doses", headers=entrar(cliente, "ELO-003")).status_code == 201

    depois = semaforo_de(cliente, equipe, "ELO-003")
    assert depois["semaforo"] == "amarelo"
    assert depois["motivo"] == "Voltou a registrar hoje, depois de 15 dias sem registro"
    assert depois["tomou_hoje"] is True
    assert depois["ultima_dose"] == cal.hoje().isoformat()


def test_reiniciar_demonstracao_volta_o_paciente_ao_vermelho(cliente):
    equipe = entrar(cliente, "EQ-001")
    paciente = entrar(cliente, "ELO-003")
    cliente.post("/doses", headers=paciente)
    assert semaforo_de(cliente, equipe, "ELO-003")["semaforo"] == "amarelo"

    assert cliente.post("/demo/reiniciar").status_code == 401  # exige o login da equipe
    assert cliente.post("/demo/reiniciar", headers=paciente).status_code == 401
    assert cliente.post("/demo/reiniciar", headers=equipe).status_code == 204

    assert semaforo_de(cliente, equipe, "ELO-003")["semaforo"] == "vermelho"
    # quem já estava com o app aberto continua logado depois de reiniciar
    assert cliente.get("/tratamento", headers=paciente).status_code == 200
