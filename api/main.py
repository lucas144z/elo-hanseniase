"""API do Elo.

Rodar da raiz do repositório:
    python -m uvicorn api.main:app --reload
Documentação automática (Swagger): http://localhost:8000/docs
"""
import os
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Query, Response, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.orm import Session

from . import calendario as cal
from . import seed
from .auth import criar_token, paciente_logado, profissional_logado
from .database import Base, engine, get_db
from .models import Dose, Paciente, Profissional, Tratamento
from .semaforo import ORDEM, classificar
from .senhas import criar_hash, hash_desatualizado, verificar_senha
from .schemas import (DiaCalendario, DoseEntrada, DoseSaida, LoginEntrada, PacienteSemaforo,
                      PainelEquipe, Token, TratamentoSaida)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)  # cria as tabelas se ainda não existirem
    yield


app = FastAPI(
    title="Elo API",
    description="API do app Elo: calendário do tratamento e registro de doses.",
    version="0.1.0",
    lifespan=lifespan,
)

# Endereços do app (Vite) que podem chamar a API. ELO_ORIGENS_REGEX libera os endereços da
# versão publicada (ex.: https://elo-hanseniase-app.onrender.com).
ORIGENS = os.getenv("ELO_ORIGENS", "http://localhost:5173,http://localhost:4173").split(",")
app.add_middleware(CORSMiddleware, allow_origins=ORIGENS,
                   allow_origin_regex=os.getenv("ELO_ORIGENS_REGEX"),
                   allow_methods=["*"], allow_headers=["*"])


def tratamento_atual(paciente: Paciente) -> Tratamento:
    if not paciente.tratamentos:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Nenhum tratamento cadastrado.")
    return max(paciente.tratamentos, key=lambda t: t.data_inicio)


@app.get("/", tags=["status"])
def raiz():
    return {"app": "Elo", "status": "ok", "documentacao": "/docs"}


@app.post("/login", response_model=Token, tags=["acesso"])
def login(entrada: LoginEntrada, db: Session = Depends(get_db)):
    codigo = entrada.codigo.strip().upper()
    paciente = db.scalar(select(Paciente).where(Paciente.codigo == codigo))
    if paciente is None or not verificar_senha(entrada.senha, paciente.senha_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Código ou senha inválidos.")
    if hash_desatualizado(paciente.senha_hash):
        paciente.senha_hash = criar_hash(entrada.senha)
        db.commit()
    return Token(access_token=criar_token(paciente.id), nome=paciente.nome)


@app.get("/tratamento", response_model=TratamentoSaida, tags=["tratamento"])
def ver_tratamento(paciente: Paciente = Depends(paciente_logado)):
    t = tratamento_atual(paciente)
    ref = cal.hoje()
    fim = cal.data_fim(t.esquema, t.data_inicio)
    total = cal.total_de_doses(t.esquema)
    tomadas = {d.data for d in t.doses}
    proxima = cal.proxima_supervisionada(t.esquema, t.data_inicio, ref)
    return TratamentoSaida(
        esquema=t.esquema,
        data_inicio=t.data_inicio,
        data_fim=fim,
        em_andamento=t.data_inicio <= ref <= fim,
        dia_atual=min(max((ref - t.data_inicio).days + 1, 0), total),
        doses_total=total,
        doses_tomadas=len(tomadas),
        tomou_hoje=ref in tomadas,
        hoje_eh_supervisionada=cal.eh_supervisionada(t.esquema, t.data_inicio, ref),
        proxima_supervisionada=proxima,
        dias_para_supervisionada=(proxima - ref).days if proxima else None,
        ubs=paciente.ubs.nome,
    )


@app.get("/doses", response_model=list[DiaCalendario], tags=["doses"])
def doses_do_mes(
    mes: str = Query(pattern=r"^\d{4}-(0[1-9]|1[0-2])$", description="Mês no formato AAAA-MM",
                     examples=["2026-11"]),
    paciente: Paciente = Depends(paciente_logado),
):
    t = tratamento_atual(paciente)
    ano, numero_mes = map(int, mes.split("-"))
    ref = cal.hoje()
    fim = cal.data_fim(t.esquema, t.data_inicio)
    tomadas = {d.data for d in t.doses}

    dias = []
    for dia in cal.dias_do_mes(ano, numero_mes):
        situacao = cal.status_do_dia(dia, t.data_inicio, fim, tomadas, ref)
        if situacao == "fora":
            tipo = None
        elif cal.eh_supervisionada(t.esquema, t.data_inicio, dia):
            tipo = "supervisionada"
        else:
            tipo = "diaria"
        dias.append(DiaCalendario(data=dia, tipo=tipo, status=situacao))
    return dias


@app.post("/doses", response_model=DoseSaida, status_code=status.HTTP_201_CREATED, tags=["doses"])
def registrar_dose(
    response: Response,
    entrada: DoseEntrada | None = None,
    paciente: Paciente = Depends(paciente_logado),
    db: Session = Depends(get_db),
):
    t = tratamento_atual(paciente)
    ref = cal.hoje()
    dia = entrada.data if entrada and entrada.data else ref

    if dia > ref:
        raise HTTPException(422, "Não dá para registrar a dose de um dia que ainda não chegou.")
    if not t.data_inicio <= dia <= cal.data_fim(t.esquema, t.data_inicio):
        raise HTTPException(422, "Esse dia está fora do tratamento.")

    existente = db.scalar(select(Dose).where(Dose.tratamento_id == t.id, Dose.data == dia))
    if existente:
        response.status_code = status.HTTP_200_OK  # já estava registrada: não duplica
        return existente

    dose = Dose(tratamento_id=t.id, data=dia)
    db.add(dose)
    db.commit()
    db.refresh(dose)
    return dose


# ----------------------------------------------------------------------------- equipe da UBS
@app.post("/equipe/login", response_model=Token, tags=["equipe da UBS"])
def login_equipe(entrada: LoginEntrada, db: Session = Depends(get_db)):
    codigo = entrada.codigo.strip().upper()
    profissional = db.scalar(select(Profissional).where(Profissional.codigo == codigo))
    if profissional is None or not verificar_senha(entrada.senha, profissional.senha_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Código ou senha inválidos.")
    if hash_desatualizado(profissional.senha_hash):
        profissional.senha_hash = criar_hash(entrada.senha)
        db.commit()
    return Token(access_token=criar_token(profissional.id, papel="equipe"), nome=profissional.nome)


@app.get("/equipe/pacientes", response_model=PainelEquipe, tags=["equipe da UBS"])
def pacientes_da_ubs(profissional: Profissional = Depends(profissional_logado)):
    """Semáforo de adesão dos pacientes da UBS do profissional, do mais urgente ao em dia."""
    ref = cal.hoje()
    linhas = []
    for paciente in profissional.ubs.pacientes:
        if not paciente.tratamentos:
            continue
        t = tratamento_atual(paciente)
        tomadas = {d.data for d in t.doses}
        total = cal.total_de_doses(t.esquema)
        linhas.append(PacienteSemaforo(
            codigo=paciente.codigo,
            nome=paciente.nome,
            esquema=t.esquema,
            dia_atual=min(max((ref - t.data_inicio).days + 1, 0), total),
            doses_total=total,
            tomou_hoje=ref in tomadas,
            proxima_supervisionada=cal.proxima_supervisionada(t.esquema, t.data_inicio, ref),
            **classificar(t.esquema, t.data_inicio, tomadas, ref),
        ))
    linhas.sort(key=lambda p: (ORDEM[p.semaforo], -p.dias_sem_registro, p.codigo))
    ubs = profissional.ubs
    return PainelEquipe(ubs=ubs.nome, municipio=ubs.municipio, uf=ubs.uf,
                        profissional=profissional.nome, pacientes=linhas)


# ----------------------------------------------------------------------------- demonstração
# Só existe na versão de demonstração (variável ELO_DEMO=1, ligada no render.yaml). Sem ela, a
# rota nem é criada: num uso real, os dados nunca são recriados.
if os.getenv("ELO_DEMO") == "1":

    @app.post("/demo/reiniciar", status_code=status.HTTP_204_NO_CONTENT, tags=["demonstração"])
    def reiniciar_demonstracao(
        profissional: Profissional = Depends(profissional_logado),
        db: Session = Depends(get_db),
    ):
        """Recria os pacientes fictícios com as datas relativas a hoje (o mesmo que a API faz ao
        iniciar). Usado antes de apresentar, para o `ELO-003` voltar ao vermelho depois dos
        ensaios. Exige o login da equipe."""
        db.close()  # libera o banco antes de apagar e recriar as tabelas
        seed.main()
