"""Sessões JWT do paciente e da equipe da UBS, criadas após validação do código e da senha."""
import os
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from .database import get_db
from .models import Paciente, Profissional

SEGREDO = os.getenv("ELO_SEGREDO", "segredo-so-para-desenvolvimento-local")
ALGORITMO = "HS256"
VALIDADE = timedelta(hours=12)

bearer = HTTPBearer(auto_error=False)


def criar_token(usuario_id: int, papel: str = "paciente") -> str:
    """O papel separa os tokens: o de paciente não abre o painel da equipe, e vice-versa."""
    payload = {"sub": str(usuario_id), "papel": papel,
               "exp": datetime.now(timezone.utc) + VALIDADE}
    return jwt.encode(payload, SEGREDO, algorithm=ALGORITMO)


def _id_do_token(credenciais: HTTPAuthorizationCredentials | None, papel: str) -> int:
    nao_autorizado = HTTPException(status.HTTP_401_UNAUTHORIZED, "Sessão expirada. Entre de novo.")
    if credenciais is None:
        raise nao_autorizado
    try:
        dados = jwt.decode(credenciais.credentials, SEGREDO, algorithms=[ALGORITMO])
    except jwt.PyJWTError:
        raise nao_autorizado
    if dados.get("papel", "paciente") != papel:
        raise nao_autorizado
    return int(dados["sub"])


def paciente_logado(
    credenciais: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> Paciente:
    """Dependência das rotas do app: devolve o paciente dono do token."""
    paciente = db.get(Paciente, _id_do_token(credenciais, "paciente"))
    if paciente is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Sessão expirada. Entre de novo.")
    return paciente


def profissional_logado(
    credenciais: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> Profissional:
    """Dependência das rotas da equipe: devolve o profissional dono do token."""
    profissional = db.get(Profissional, _id_do_token(credenciais, "equipe"))
    if profissional is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Sessão expirada. Entre de novo.")
    return profissional
