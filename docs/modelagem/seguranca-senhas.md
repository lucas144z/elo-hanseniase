# Autenticação e armazenamento de senhas

No Elo, o paciente entra com código e senha. A API verifica a senha e emite um JWT; o banco guarda
`senha_hash`, nunca a senha original. O protótipo usa Argon2id por meio da biblioteca `argon2-cffi`.

## Por que não guardar senha em texto puro

Se a base ou um backup for copiado, senhas em texto puro revelam imediatamente as credenciais dos
usuários. Como muita gente reutiliza senhas em outros serviços, uma única exposição pode abrir
contas fora do Elo também. A API só precisa verificar uma senha apresentada; não precisa recuperar
ou descriptografar a senha original.

## Hash rápido não é hash de senha

MD5, SHA-1 e SHA-512 são funções criptográficas gerais, projetadas para calcular hashes rapidamente.
Essa velocidade ajuda atacantes a testar muitas combinações em paralelo, especialmente com GPUs.
Hash rápido também permite comparar listas pré-calculadas — rainbow tables — com hashes roubados.
Mesmo SHA-512 não se torna adequado apenas por produzir um resumo maior.

Um **salt** aleatório, exclusivo por senha, faz com que senhas iguais produzam hashes diferentes.
Ele impede a reutilização direta de rainbow tables e exige recalcular os testes para cada registro.
O salt não é segredo: fica embutido na representação codificada do hash junto com o algoritmo e
seus parâmetros.

## Algoritmos próprios para senha

- **bcrypt** e **PBKDF2** foram feitos para tornar cada tentativa de senha mais cara do que um hash
  rápido. O custo pode ser ajustado. São alternativas conhecidas, úteis para compatibilidade ou
  ambientes que exigem implementações validadas específicas.
- **Argon2id** combina acesso à memória independente de dados e dependente de dados. O custo de
  memória dificulta que atacantes usem GPUs para testar grandes quantidades de senhas com baixo
  custo. A implementação usa salt aleatório e registra os parâmetros no hash.
- **Pepper** é um segredo adicional da aplicação, compartilhado e guardado fora do banco, por
  exemplo em um gerenciador de segredos. Pode aumentar a proteção se apenas o banco vazar, mas
  exige gestão, rotação e plano de recuperação. Este protótipo não usa pepper; para adotá-lo, a
  chave ficaria fora do repositório e do banco, nunca em código ou `.env` versionado.

## Como o Elo aplica isso

1. `api.seed` cria hashes individuais de demonstração com Argon2id; o banco não recebe a senha em
   texto puro.
2. `POST /login` verifica o código e a senha. Em caso de falha, a resposta não revela qual dos dois
   estava incorreto.
3. Depois de um login válido, a API pode atualizar o hash se os parâmetros configurados mudarem.
4. Para a demonstração, todos os cadastros fictícios usam `EloTeste123!`; não reutilize essa senha
   em outro ambiente.

Hash de senha não é criptografia: não há chave para recuperar a senha. A senha é derivada em uma
operação lenta e com uso de memória e, no login, a tentativa é verificada contra o hash armazenado.
