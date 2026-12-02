# Modelagem do banco

Responsável: Renato.

## Diagrama entidade-relacionamento

![Diagrama entidade-relacionamento do banco do Elo](der.svg)

O diagrama representa o banco implementado pela API. `ubs` atende vários pacientes e tem vários
profissionais na equipe; cada paciente tem um cadastro em uma UBS e pode ter vários tratamentos;
cada tratamento pode registrar várias doses. As chaves estrangeiras preservam esses vínculos. As
senhas são guardadas como hash Argon2id em `paciente.senha_hash` e `profissional.senha_hash`.

## Dicionário de dados

Tipos abaixo correspondem aos tipos SQL usuais gerados pelo SQLAlchemy. `PK` identifica a chave
primária; `FK` identifica uma chave estrangeira. Campos obrigatórios são `NOT NULL`.

### `ubs` — unidades básicas de saúde

| Coluna | Tipo | Obrigatória | Chave / regra | Descrição | Exemplo |
|---|---|---:|---|---|---|
| `id` | INTEGER | Sim | PK | Identificador da UBS | `1` |
| `nome` | VARCHAR(120) | Sim |  | Nome da unidade | `UBS Jardim das Flores` |
| `municipio` | VARCHAR(80) | Sim |  | Município da unidade | `Cuiabá` |
| `uf` | VARCHAR(2) | Sim |  | Sigla do estado | `MT` |

### `profissional` — equipe da UBS (painel do semáforo)

| Coluna | Tipo | Obrigatória | Chave / regra | Descrição | Exemplo |
|---|---|---:|---|---|---|
| `id` | INTEGER | Sim | PK | Identificador interno | `1` |
| `codigo` | VARCHAR(20) | Sim | Único | Código de acesso ao painel da equipe | `EQ-001` |
| `senha_hash` | VARCHAR(255) | Sim |  | Hash de senha Argon2id, com salt e parâmetros incluídos | `$argon2id$...` |
| `nome` | VARCHAR(120) | Sim |  | Nome fictício no seed; em uso real, dado pessoal | `Enf. Carla Souza` |
| `ubs_id` | INTEGER | Sim | FK → `ubs.id` | UBS em que trabalha; o painel mostra só os pacientes dela | `1` |

### `paciente` — pessoas acompanhadas pelo Elo

| Coluna | Tipo | Obrigatória | Chave / regra | Descrição | Exemplo |
|---|---|---:|---|---|---|
| `id` | INTEGER | Sim | PK | Identificador interno | `1` |
| `codigo` | VARCHAR(20) | Sim | Único | Código de acesso entregue pela UBS | `ELO-001` |
| `senha_hash` | VARCHAR(255) | Sim |  | Hash de senha Argon2id, com salt e parâmetros incluídos | `$argon2id$...` |
| `nome` | VARCHAR(120) | Sim |  | Nome fictício no seed; em uso real, dado pessoal | `Maria Aparecida` |
| `ubs_id` | INTEGER | Sim | FK → `ubs.id` | UBS de referência do paciente | `1` |

### `tratamento` — esquemas terapêuticos

| Coluna | Tipo | Obrigatória | Chave / regra | Descrição | Exemplo |
|---|---|---:|---|---|---|
| `id` | INTEGER | Sim | PK | Identificador do tratamento | `1` |
| `paciente_id` | INTEGER | Sim | FK → `paciente.id` | Paciente a quem pertence o tratamento | `1` |
| `esquema` | VARCHAR(2) | Sim | CHECK: `PB` ou `MB` | Classificação do esquema | `MB` |
| `data_inicio` | DATE | Sim |  | Primeiro dia do tratamento | `2026-09-13` |

### `dose` — doses registradas

| Coluna | Tipo | Obrigatória | Chave / regra | Descrição | Exemplo |
|---|---|---:|---|---|---|
| `id` | INTEGER | Sim | PK | Identificador do registro | `1` |
| `tratamento_id` | INTEGER | Sim | FK → `tratamento.id` | Tratamento a que a dose pertence | `1` |
| `data` | DATE | Sim | Único com `tratamento_id` | Dia a que a dose se refere | `2026-11-27` |
| `registrada_em` | DATETIME | Sim |  | Instante em que a dose foi registrada | `2026-11-27 08:30` |

## Normalização

- **1FN:** cada campo guarda um valor por linha; não há listas de pacientes, tratamentos ou doses
  dentro de uma coluna. Cada dose é uma linha própria.
- **2FN:** cada tabela usa uma chave primária simples (`id`), então nenhum atributo não chave
  depende apenas de parte de uma chave composta. Em `dose`, a regra única
  (`tratamento_id`, `data`) também representa o fato de que existe no máximo um registro por dia
  de tratamento.
- **3FN:** os atributos descrevem a chave, a chave toda e nada além da chave. Por exemplo, nome,
  município e UF da UBS ficam em `ubs`; `paciente` e `profissional` guardam apenas `ubs_id`, sem
  repetir esses dados.
  Esquema e início ficam no tratamento; datas de fim, quantidade de doses e tipo diária/supervisionada
  são derivados pelas regras do calendário e não duplicados na tabela. O semáforo de adesão também
  é calculado na hora, a partir das doses, e não fica guardado.

## Dados fictícios para demonstração

O comando `python -m api.seed` recria o banco e gera três UBS, um profissional por UBS
(`EQ-001` a `EQ-003`) e oito pacientes inventados. As datas
partem da data atual e a rotina inclui perfis em dia, irregulares, com pausa de 15 dias, início
ontem e tratamento PB próximo do fim; os esquemas PB e MB estão representados. A senha de teste
para todos é `EloTeste123!`; o seed salva somente o hash Argon2id.

> O seed apaga e recria as tabelas. Rode somente no banco de demonstração, nunca em uma base com
> dados que devam ser preservados.

## Armazenamento de senhas

O fluxo de login e os conceitos de segurança estão documentados em
[`seguranca-senhas.md`](seguranca-senhas.md).
