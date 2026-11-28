"""Hash e verificação de senhas com Argon2id."""
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

_hasher = PasswordHasher()  # Argon2id, salt aleatório e parâmetros padrão da biblioteca


def criar_hash(senha: str) -> str:
    """Armazena apenas o hash codificado; nunca guarda a senha em texto puro."""
    return _hasher.hash(senha)


def verificar_senha(senha: str, senha_hash: str) -> bool:
    try:
        return _hasher.verify(senha_hash, senha)
    except (VerificationError, InvalidHashError, TypeError, ValueError):
        return False


def hash_desatualizado(senha_hash: str) -> bool:
    try:
        return _hasher.check_needs_rehash(senha_hash)
    except (VerificationError, InvalidHashError, TypeError, ValueError):
        return False
