"""Semáforo de adesão do painel da equipe da UBS, sem depender do banco.

Olha só os dias que já terminaram (até ontem): a dose de hoje ainda pode ser registrada.

- vermelho  (risco de abandono): 7 dias seguidos ou mais sem registrar a dose;
- amarelo   (atenção): 2 a 6 dias seguidos sem registro, sem registro da última dose na UBS
            ou menos de 80% das doses registradas nos últimos 30 dias;
- verde     (em dia): nenhum dos sinais acima;
- concluido: o tratamento já terminou.

Os limites são uma escolha do protótipo, para validar com a equipe de saúde.
"""
from datetime import date, timedelta

from .calendario import INTERVALO, data_fim

DIAS_ABANDONO = 7
DIAS_ATENCAO = 2
ADESAO_MINIMA = 0.8
JANELA = 30  # dias usados no cálculo da adesão

ORDEM = {"vermelho": 0, "amarelo": 1, "verde": 2, "concluido": 3}


def classificar(esquema: str, inicio: date, tomadas: set[date], ref: date) -> dict:
    """Devolve o semáforo do paciente, o motivo e os números usados na decisão."""
    fim = data_fim(esquema, inicio)
    ultima = max((d for d in tomadas if d < ref), default=None)

    if ref > fim:
        return dict(semaforo="concluido", motivo=f"Tratamento concluído em {fim:%d/%m}",
                    ultima_dose=ultima, dias_sem_registro=0, adesao_30d=None)
    if ref <= inicio:
        return dict(semaforo="verde", motivo="Começou o tratamento hoje",
                    ultima_dose=None, dias_sem_registro=0, adesao_30d=None)

    ontem = ref - timedelta(days=1)
    sem_registro = (ontem - ultima).days if ultima else (ontem - inicio).days + 1

    inicio_janela = max(inicio, ontem - timedelta(days=JANELA - 1))
    dias_janela = (ontem - inicio_janela).days + 1
    feitas = sum(1 for d in tomadas if inicio_janela <= d <= ontem)
    adesao = feitas / dias_janela

    ultima_na_ubs = inicio + timedelta(days=(ontem - inicio).days // INTERVALO * INTERVALO)

    if sem_registro >= DIAS_ABANDONO:
        semaforo, motivo = "vermelho", f"{sem_registro} dias seguidos sem registrar a dose"
    elif sem_registro >= DIAS_ATENCAO:
        semaforo, motivo = "amarelo", f"{sem_registro} dias seguidos sem registrar a dose"
    elif ultima_na_ubs not in tomadas:
        semaforo, motivo = "amarelo", f"Sem registro da dose na UBS de {ultima_na_ubs:%d/%m}"
    elif adesao < ADESAO_MINIMA:
        semaforo, motivo = "amarelo", (f"Registrou {adesao:.0%} das doses nos últimos "
                                       f"{dias_janela} dias")
    else:
        semaforo, motivo = "verde", "Em dia"

    return dict(semaforo=semaforo, motivo=motivo, ultima_dose=ultima,
                dias_sem_registro=sem_registro, adesao_30d=round(adesao, 3))
