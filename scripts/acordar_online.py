"""Acorda a versão online do Elo antes de apresentar e, se quiser, mantém acordada.

No plano gratuito do Render, a API e os painéis dormem depois de 15 minutos sem uso e levam cerca
de 1 minuto para acordar. Rode uns 10 minutos antes de apresentar, da raiz do repositório:

    python scripts/acordar_online.py                 # acorda tudo, confere o login e o semáforo
    python scripts/acordar_online.py --manter 10     # ... e continua chamando a cada 10 minutos
    python scripts/acordar_online.py --reiniciar     # recria os dados fictícios (ELO-003 volta ao vermelho)

Com --local, faz o mesmo com o projeto rodando no seu computador. Só usa a biblioteca padrão.
"""
import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

ONLINE = {
    "API": "https://elo-hanseniase-api.onrender.com",
    "App do paciente": "https://elo-hanseniase-app.onrender.com",
    "Painéis": "https://elo-hanseniase-painel.onrender.com",
}
LOCAL = {
    "API": "http://localhost:8000",
    "App do paciente": "http://localhost:5173",
    "Painéis": "http://localhost:8501",
}
CAMINHO_DE_TESTE = {"API": "/", "App do paciente": "/", "Painéis": "/_stcore/health"}
EQUIPE = {"codigo": "EQ-001", "senha": "EloTeste123!"}  # acesso de demonstração, público no README
ESPERA_MAXIMA = 180  # segundos tentando acordar cada parte


def agora() -> str:
    return datetime.now().strftime("%H:%M:%S")


def pedir(url: str, metodo: str = "GET", dados: dict | None = None, token: str | None = None,
          timeout: float = 60) -> tuple[int, bytes]:
    """Faz o pedido e devolve (código HTTP, corpo). Código 0 = não houve resposta."""
    cabecalhos = {"User-Agent": "elo-acordar-online"}
    corpo = None
    if dados is not None:
        corpo = json.dumps(dados).encode()
        cabecalhos["Content-Type"] = "application/json"
    if token:
        cabecalhos["Authorization"] = f"Bearer {token}"
    pedido = urllib.request.Request(url, data=corpo, headers=cabecalhos, method=metodo)
    try:
        with urllib.request.urlopen(pedido, timeout=timeout) as resposta:
            return resposta.status, resposta.read()
    except urllib.error.HTTPError as erro:
        return erro.code, erro.read()
    except (urllib.error.URLError, TimeoutError, OSError):
        return 0, b""


def acordar(nome: str, base: str) -> tuple[str, bool, float]:
    """Chama até a parte responder 200: no Render, o primeiro pedido acorda o serviço."""
    inicio = time.monotonic()
    while True:
        codigo, _ = pedir(base + CAMINHO_DE_TESTE[nome])
        segundos = time.monotonic() - inicio
        if codigo == 200:
            return nome, True, segundos
        if segundos > ESPERA_MAXIMA:
            return nome, False, segundos
        time.sleep(5)


def acordar_tudo(bases: dict[str, str]) -> bool:
    print(f"[{agora()}] Acordando {', '.join(bases)} (pode levar até 1 minuto)...")
    with ThreadPoolExecutor(len(bases)) as executor:
        resultados = list(executor.map(lambda item: acordar(*item), bases.items()))
    for nome, respondeu, segundos in resultados:
        situacao = f"ok, respondeu em {segundos:.0f} s" if respondeu else "SEM RESPOSTA"
        print(f"    {nome:<16} {situacao}")
    return all(respondeu for _, respondeu, _ in resultados)


def entrar_como_equipe(api: str) -> str | None:
    codigo, corpo = pedir(api + "/equipe/login", "POST", EQUIPE)
    if codigo != 200:
        print(f"    Login da equipe falhou (HTTP {codigo}).")
        return None
    return json.loads(corpo)["access_token"]


def mostrar_semaforo(api: str, token: str) -> None:
    codigo, corpo = pedir(api + "/equipe/pacientes", token=token)
    if codigo != 200:
        print(f"    Não consegui ler o semáforo (HTTP {codigo}).")
        return
    painel = json.loads(corpo)
    print(f"[{agora()}] Semáforo da {painel['ubs']} (login {EQUIPE['codigo']}):")
    for p in painel["pacientes"]:
        hoje = "  [registrou hoje]" if p["tomou_hoje"] else ""
        print(f"    {p['codigo']}  {p['semaforo']:<9} {p['motivo']}{hoje}")


def reiniciar(api: str, token: str) -> bool:
    codigo, _ = pedir(api + "/demo/reiniciar", "POST", token=token)
    if codigo == 204:
        print(f"[{agora()}] Dados de demonstração recriados.")
        return True
    if codigo == 404:
        print("    Essa versão da API não tem a rota /demo/reiniciar: suba as mudanças e confira "
              "a variável ELO_DEMO=1 no Render.")
    else:
        print(f"    Não consegui reiniciar (HTTP {codigo}).")
    return False


def manter_acordado(bases: dict[str, str], minutos: float, ate: str | None) -> None:
    fim = f" até as {ate}" if ate else ""
    print(f"[{agora()}] Mantendo acordado{fim}: uma chamada a cada {minutos:g} minutos. "
          "Ctrl+C para parar.")
    try:
        while not (ate and datetime.now().strftime("%H:%M") >= ate):
            time.sleep(minutos * 60)
            codigos = {nome: pedir(base + CAMINHO_DE_TESTE[nome])[0] for nome, base in bases.items()}
            resumo = " | ".join(f"{nome}: {'ok' if c == 200 else f'HTTP {c}'}"
                                for nome, c in codigos.items())
            print(f"[{agora()}] {resumo}")
    except KeyboardInterrupt:
        print("\nParado.")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")  # terminais do Windows sem UTF-8
    parser = argparse.ArgumentParser(description="Acorda (e mantém acordada) a versão online do Elo.")
    parser.add_argument("--local", action="store_true", help="usar o projeto rodando no computador")
    parser.add_argument("--reiniciar", action="store_true",
                        help="recriar os dados fictícios antes de apresentar (ELO-003 volta ao vermelho)")
    parser.add_argument("--manter", type=float, metavar="MINUTOS",
                        help="continuar chamando a cada N minutos (o Render dorme depois de 15)")
    parser.add_argument("--ate", metavar="HH:MM", help="com --manter, parar neste horário")
    args = parser.parse_args()
    if args.ate:
        try:
            args.ate = datetime.strptime(args.ate, "%H:%M").strftime("%H:%M")
        except ValueError:
            parser.error("use --ate no formato HH:MM, por exemplo --ate 21:30")

    bases = LOCAL if args.local else ONLINE
    tudo_ok = acordar_tudo(bases)

    token = entrar_como_equipe(bases["API"]) if tudo_ok else None
    if token and args.reiniciar:
        tudo_ok = reiniciar(bases["API"], token) and tudo_ok
    if token:
        mostrar_semaforo(bases["API"], token)
    else:
        tudo_ok = False

    print(f"[{agora()}] " + ("Tudo pronto para apresentar." if tudo_ok else
                            "ATENÇÃO: alguma parte não respondeu. Use o plano B (versão local ou vídeo)."))
    if args.manter:
        manter_acordado(bases, args.manter, args.ate)
    return 0 if tudo_ok else 1


if __name__ == "__main__":
    sys.exit(main())
