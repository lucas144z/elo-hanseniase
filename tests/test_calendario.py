"""Regras do tratamento (PQT-U): cartela de 28 dias, 6 meses no PB e 12 no MB."""
from datetime import date, timedelta

from api import calendario as cal

INICIO = date(2026, 9, 1)


def test_total_de_doses_segue_a_cartela():
    assert cal.total_de_doses("PB") == 168  # 6 cartelas de 28 dias
    assert cal.total_de_doses("MB") == 336  # 12 cartelas de 28 dias


def test_data_de_fim_e_28_dias_depois_da_ultima_supervisionada():
    assert cal.data_fim("PB", INICIO) == INICIO + timedelta(days=167)
    assert cal.data_fim("MB", INICIO) == INICIO + timedelta(days=335)


def test_supervisionada_a_cada_28_dias():
    assert cal.eh_supervisionada("PB", INICIO, INICIO)
    assert cal.eh_supervisionada("PB", INICIO, INICIO + timedelta(days=28))
    assert not cal.eh_supervisionada("PB", INICIO, INICIO + timedelta(days=27))
    assert not cal.eh_supervisionada("PB", INICIO, INICIO - timedelta(days=28))


def test_quantidade_de_supervisionadas_por_esquema():
    for esquema, esperado in (("PB", 6), ("MB", 12)):
        fim = cal.data_fim(esquema, INICIO)
        dias = (INICIO + timedelta(days=n) for n in range((fim - INICIO).days + 1))
        assert sum(cal.eh_supervisionada(esquema, INICIO, d) for d in dias) == esperado


def test_proxima_supervisionada():
    assert cal.proxima_supervisionada("PB", INICIO, INICIO) == INICIO
    assert cal.proxima_supervisionada("PB", INICIO, INICIO + timedelta(days=1)) == INICIO + timedelta(days=28)
    ultima = INICIO + timedelta(days=5 * 28)  # 6ª e última supervisionada do PB
    assert cal.proxima_supervisionada("PB", INICIO, ultima) == ultima
    assert cal.proxima_supervisionada("PB", INICIO, ultima + timedelta(days=1)) is None


def test_status_de_cada_dia():
    fim = cal.data_fim("PB", INICIO)
    hoje = INICIO + timedelta(days=10)
    tomadas = {INICIO, INICIO + timedelta(days=1)}
    assert cal.status_do_dia(INICIO - timedelta(days=1), INICIO, fim, tomadas, hoje) == "fora"
    assert cal.status_do_dia(INICIO, INICIO, fim, tomadas, hoje) == "tomada"
    assert cal.status_do_dia(INICIO + timedelta(days=2), INICIO, fim, tomadas, hoje) == "esquecida"
    assert cal.status_do_dia(hoje, INICIO, fim, tomadas, hoje) == "hoje"
    assert cal.status_do_dia(hoje + timedelta(days=1), INICIO, fim, tomadas, hoje) == "futura"
    assert cal.status_do_dia(fim + timedelta(days=1), INICIO, fim, tomadas, hoje) == "fora"
