"""Semáforo de adesão do painel da equipe da UBS, sem depender do banco.

As faltas só contam nos dias que já terminaram (até ontem): a dose de hoje ainda pode ser
registrada. Já o registro de hoje conta a favor: quem estava sem registrar e voltou hoje sai do
vermelho, mas fica em amarelo, porque a equipe ainda precisa entender por que ele parou.

- vermelho  (risco de abandono): 7 dias seguidos ou mais sem registrar a dose;
- amarelo   (atenção): voltou a registrar hoje depois de 2 dias ou mais sem registro,
            2 a 6 dias seguidos sem registro, sem registro da última dose na UBS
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
    """Devolve o semáforo do paciente, o motivo e os números usados na decisão.

    `dias_sem_registro` conta os dias seguidos sem registro até ontem; `ultima_dose` já
    considera a dose de hoje, se ela foi registrada.
    """
    fim = data_fim(esquema, inicio)
    tomou_hoje = ref in tomadas
    ultima_antes = max((d for d in tomadas if d < ref), default=None)
    ultima = ref if tomou_hoje else ultima_antes

    if ref > fim:
        return dict(semaforo="concluido", motivo=f"Tratamento concluído em {fim:%d/%m}",
                    ultima_dose=ultima_antes, dias_sem_registro=0, adesao_30d=None)
    if ref <= inicio:
        return dict(semaforo="verde", motivo="Começou o tratamento hoje",
                    ultima_dose=ultima, dias_sem_registro=0, adesao_30d=None)

    ontem = ref - timedelta(days=1)
    sem_registro = (ontem - ultima_antes).days if ultima_antes else (ontem - inicio).days + 1

    inicio_janela = max(inicio, ontem - timedelta(days=JANELA - 1))
    dias_janela = (ontem - inicio_janela).days + 1
    feitas = sum(1 for d in tomadas if inicio_janela <= d <= ontem)
    adesao = feitas / dias_janela

    ultima_na_ubs = inicio + timedelta(days=(ontem - inicio).days // INTERVALO * INTERVALO)

    if tomou_hoje and sem_registro >= DIAS_ATENCAO:
        voltou = "Voltou a registrar hoje" if ultima_antes else "Registrou a primeira dose hoje"
        semaforo, motivo = "amarelo", f"{voltou}, depois de {sem_registro} dias sem registro"
    elif sem_registro >= DIAS_ABANDONO:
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
