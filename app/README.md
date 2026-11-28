# App do paciente

PWA em React + Vite. Precisa do [Node.js](https://nodejs.org) (versão LTS) e da API rodando
(ver [`api/README.md`](../api/README.md)).

## Como rodar

```bash
cd app
npm install
npm run dev
```

Abra **http://localhost:5173** e entre com `ELO-001` e a senha `EloTeste123!`. Todos os oito
pacientes fictícios usam essa senha depois de rodar o seed. Para ver como celular no Chrome:
F12 e depois Ctrl+Shift+M.

Para testar a instalação e o modo offline (o service worker só funciona no build):

```bash
npm run build
npm run preview   # http://localhost:4173
```

## Telas

| Tela | Arquivo | Responsável |
|---|---|---|
| Entrada (código e senha do paciente) | `src/telas/Entrada.jsx` | Lucas |
| Hoje (botão "Tomei") | `src/telas/Hoje.jsx` | Lucas |
| Calendário do mês | `src/telas/Calendario.jsx` | Lucas |
| Lembrete | `src/lembretes/ConfigLembrete.jsx` | Rodrigo |

`src/api.js` concentra as chamadas à API. Para apontar para outro endereço, crie `app/.env`
com `VITE_API_URL=http://endereco-da-api`.

## Lembretes e PWA (Rodrigo)

Na aba **Lembrete** o paciente escolhe o horário e ativa o aviso diário. A notificação diz só
**"Elo — Já marcou o de hoje?"**, nunca o nome da doença. Ao tocar em "Tomei", o aviso do dia é
cancelado.

| Arquivo | O que faz |
|---|---|
| `src/lembretes/index.js` | `marcarDoseDeHoje()` (chamada pela tela Hoje) e `iniciarLembretes()` (chamada ao abrir o app) |
| `src/lembretes/armazenamento.js` | horário e dias marcados, guardados só no aparelho (`localStorage`) |
| `src/lembretes/notificacoes.js` | pede permissão, mostra, agenda e confere o aviso |
| `src/lembretes/tela.js` | tela do horário, exibida pela aba Lembrete (`ConfigLembrete.jsx`) |
| `public/lembretes-sw.js` | aviso em segundo plano e clique na notificação; importado pelo service worker que o Vite gera |
| `public/icons/elo-192.png`, `elo-512.png` | ícone do app instalado: os elos em fundo roxo, sem cruz |

O botão **Instalar app** aparece na aba Lembrete quando o navegador permite instalar. O service
worker só existe no build (`npm run build` + `npm run preview`); no `npm run dev` o aviso de teste
usa a notificação direta do navegador.

**Limite conhecido:** navegadores não garantem aviso no horário exato com o app fechado. O módulo
avisa no horário com o app aberto, confere ao voltar para o app e usa *periodic background sync*
onde existe (Chrome/Android com o app instalado). Entrega garantida exige Web Push com servidor,
previsto para a banca.
