"""Conexão com o banco.

Por padrão usa SQLite (arquivo api/elo.db), que não precisa instalar nada.
Para usar PostgreSQL, crie o arquivo api/.env (ele não vai para o GitHub) com:
    DATABASE_URL=postgresql+psycopg2://usuario:senha@localhost:5432/elo
"""
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

PASTA_API = Path(__file__).resolve().parent
load_dotenv(PASTA_API / ".env")  # se o arquivo não existir, segue com SQLite
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{(PASTA_API / 'elo.db').as_posix()}")
# Provedores como o Render entregam postgres:// ou postgresql:// sem dizer o driver; sem driver,
# o SQLAlchemy 2.1 procura o psycopg 3, mas o projeto instala o psycopg2.
for prefixo in ("postgres://", "postgresql://"):
    if DATABASE_URL.startswith(prefixo):
        DATABASE_URL = "postgresql+psycopg2://" + DATABASE_URL[len(prefixo):]

# check_same_thread é uma opção só do SQLite
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    pass


def get_db():
    """Abre uma sessão por requisição e fecha no final."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
