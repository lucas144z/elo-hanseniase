"""Dados fictícios para o protótipo.

Rodar da raiz do repositório:
    python -m api.seed

Apaga o banco e recria com pacientes inventados. As datas são calculadas a
partir de hoje, então a demonstração sempre mostra um tratamento em andamento.
A dose de hoje fica em aberto para dar para testar o botão "Tomei".

Credenciais de demonstração: senha comum documentada em api/README.md; o banco guarda hashes.
"""
import random
from datetime import datetime, time, timedelta

from .calendario import data_fim, hoje
from .database import Base, SessionLocal, engine
from .models import UBS, Dose, Paciente, Profissional, Tratamento
from .senhas import criar_hash


def registrar_doses(
    tratamento: Tratamento, chance: float, rng: random.Random,
    parar_ha_dias: int | None = None,
) -> None:
    """Marca como tomadas as doses de antes de hoje, cada uma com a chance indicada."""
    dia = tratamento.data_inicio
    ultimo = min(hoje() - timedelta(days=1), data_fim(tratamento.esquema, tratamento.data_inicio))
    if parar_ha_dias is not None:
        ultimo = min(ultimo, hoje() - timedelta(days=parar_ha_dias + 1))
    while dia <= ultimo:
        if rng.random() < chance:
            horario = time(hour=rng.randint(7, 21), minute=rng.randint(0, 59))
            tratamento.doses.append(Dose(data=dia, registrada_em=datetime.combine(dia, horario)))
        dia += timedelta(days=1)


def main() -> None:
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    rng = random.Random(42)  # semente fixa: sempre gera os mesmos dados

    unidades = [
        UBS(nome="UBS Jardim das Flores", municipio="Cuiabá", uf="MT"),
        UBS(nome="UBS Vila Esperança", municipio="Imperatriz", uf="MA"),
        UBS(nome="UBS Rio Verde", municipio="Marabá", uf="PA"),
    ]
    pacientes = [
        # código, nome fictício, esquema, dias desde início, adesão, UBS, dias sem dose
        ("ELO-001", "Maria Aparecida", "MB", 75, 0.92, 0, None),
        ("ELO-002", "João Batista", "PB", 20, 0.60, 0, None),
        ("ELO-003", "Ana Luiza Ferreira", "MB", 90, 0.98, 0, 15),  # possível abandono
        ("ELO-004", "Paulo Henrique Lima", "PB", 1, 1.00, 2, None),  # começou ontem
        ("ELO-005", "Sônia Martins Costa", "PB", 160, 0.96, 0, None),  # perto do fim (PB = 168 dias)
        ("ELO-006", "Carlos Eduardo Nunes", "MB", 120, 0.55, 1, None),  # irregular
        ("ELO-007", "Joana Ribeiro Alves", "PB", 45, 0.99, 2, None),  # em dia
        ("ELO-008", "Marcos Vinícius Rocha", "MB", 10, 0.80, 0, None),
    ]

    profissionais = [
        # código, nome fictício, UBS
        ("EQ-001", "Enf. Carla Souza", 0),
        ("EQ-002", "Enf. Ricardo Alves", 1),
        ("EQ-003", "Enf. Patrícia Gomes", 2),
    ]

    with SessionLocal() as db:
        db.add_all(unidades)
        for codigo, nome, unidade in profissionais:
            db.add(Profissional(codigo=codigo, senha_hash=criar_hash("EloTeste123!"),
                                nome=nome, ubs=unidades[unidade]))
        for codigo, nome, esquema, dias_atras, chance, unidade, parar_ha_dias in pacientes:
            paciente = Paciente(
                codigo=codigo, senha_hash=criar_hash("EloTeste123!"),
                nome=nome, ubs=unidades[unidade],
            )
            tratamento = Tratamento(
                paciente=paciente, esquema=esquema, data_inicio=hoje() - timedelta(days=dias_atras)
            )
            registrar_doses(tratamento, chance, rng, parar_ha_dias)
            db.add(paciente)
        db.commit()

    print(f"Banco recriado com {len(unidades)} UBS, {len(profissionais)} profissionais e "
          f"{len(pacientes)} pacientes fictícios.")
    print("Senha de demonstração para todos: EloTeste123!")


if __name__ == "__main__":
    main()
