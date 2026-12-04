"""Regras do semáforo de adesão (api/semaforo.py)."""
from datetime import date, timedelta

from api.semaforo import classificar

HOJE = date(2026, 12, 8)
INICIO = HOJE - timedelta(days=40)  # supervisionadas em INICIO e INICIO + 28 (= HOJE - 12)
UBS_MAIS_RECENTE = INICIO + timedelta(days=28)


def antes(n: int) -> date:
    return HOJE - timedelta(days=n)


def dias(de: date, ate: date, exceto=()) -> set[date]:
    """Dias de `de` a `ate` (inclusive), menos os de `exceto`."""
    todos = {de + timedelta(days=n) for n in range((ate - de).days + 1)}
    return todos - set(exceto)


def test_em_dia():
    r = classificar("MB", INICIO, dias(INICIO, antes(1)), HOJE)
    assert (r["semaforo"], r["motivo"]) == ("verde", "Em dia")
    assert r["dias_sem_registro"] == 0


def test_dose_de_hoje_em_aberto_nao_conta_como_falta():
    r = classificar("MB", INICIO, dias(INICIO, antes(1)), HOJE)
    assert r["semaforo"] == "verde"
    assert r["ultima_dose"] == antes(1)


def test_um_dia_sem_registro_ainda_nao_alerta():
    r = classificar("MB", INICIO, dias(INICIO, antes(2)), HOJE)
    assert r["semaforo"] == "verde"
    assert r["dias_sem_registro"] == 1


def test_sete_dias_sem_registro_e_risco_de_abandono():
    r = classificar("MB", INICIO, dias(INICIO, antes(8)), HOJE)
    assert r["semaforo"] == "vermelho"
    assert r["motivo"] == "7 dias seguidos sem registrar a dose"


def test_seis_dias_sem_registro_e_atencao():
    r = classificar("MB", INICIO, dias(INICIO, antes(7)), HOJE)
    assert r["semaforo"] == "amarelo"
    assert r["motivo"] == "6 dias seguidos sem registrar a dose"


def test_falta_na_dose_da_ubs_e_atencao():
    r = classificar("MB", INICIO, dias(INICIO, antes(1), exceto=[UBS_MAIS_RECENTE]), HOJE)
    assert r["semaforo"] == "amarelo"
    assert r["motivo"] == f"Sem registro da dose na UBS de {UBS_MAIS_RECENTE:%d/%m}"


def test_adesao_abaixo_de_80_por_cento_e_atencao():
    faltas = [antes(n) for n in (2, 4, 6, 8, 10, 14, 16, 18, 20, 22)]  # 10 faltas soltas em 30 dias
    r = classificar("MB", INICIO, dias(INICIO, antes(1), exceto=faltas), HOJE)
    assert r["semaforo"] == "amarelo"
    assert r["motivo"] == "Registrou 67% das doses nos últimos 30 dias"
    assert r["adesao_30d"] == 0.667


def test_tratamento_concluido():
    inicio = HOJE - timedelta(days=200)  # PB dura 168 dias
    r = classificar("PB", inicio, dias(inicio, inicio + timedelta(days=167)), HOJE)
    assert r["semaforo"] == "concluido"


def test_comecou_hoje():
    r = classificar("PB", HOJE, set(), HOJE)
    assert (r["semaforo"], r["motivo"]) == ("verde", "Começou o tratamento hoje")


# ----------------------------------------------------------------- quem volta a registrar hoje
def test_quem_estava_no_vermelho_e_registra_hoje_vai_para_o_amarelo():
    tomadas = dias(INICIO, antes(16)) | {HOJE}  # 15 dias sem registro e voltou hoje
    r = classificar("MB", INICIO, tomadas, HOJE)
    assert r["semaforo"] == "amarelo"
    assert r["motivo"] == "Voltou a registrar hoje, depois de 15 dias sem registro"
    assert r["ultima_dose"] == HOJE
    assert r["dias_sem_registro"] == 15  # a sequência que a equipe precisa entender


def test_quem_estava_no_amarelo_por_dias_seguidos_e_registra_hoje_segue_em_atencao():
    tomadas = dias(INICIO, antes(4)) | {HOJE}  # 3 dias sem registro e voltou hoje
    r = classificar("MB", INICIO, tomadas, HOJE)
    assert r["semaforo"] == "amarelo"
    assert r["motivo"] == "Voltou a registrar hoje, depois de 3 dias sem registro"


def test_quem_esta_em_dia_e_registra_hoje_segue_verde():
    r = classificar("MB", INICIO, dias(INICIO, HOJE), HOJE)
    assert (r["semaforo"], r["motivo"]) == ("verde", "Em dia")
    assert r["ultima_dose"] == HOJE


def test_primeira_dose_registrada_depois_de_dias_sem_registro():
    inicio = HOJE - timedelta(days=10)
    r = classificar("PB", inicio, {HOJE}, HOJE)
    assert r["semaforo"] == "amarelo"
    assert r["motivo"] == "Registrou a primeira dose hoje, depois de 10 dias sem registro"


def test_no_dia_seguinte_ao_retorno_continua_em_atencao():
    tomadas = dias(INICIO, antes(17)) | {antes(1)}  # voltou ontem depois de 15 dias
    r = classificar("MB", INICIO, tomadas, HOJE)
    assert r["semaforo"] == "amarelo"
    assert r["dias_sem_registro"] == 0
