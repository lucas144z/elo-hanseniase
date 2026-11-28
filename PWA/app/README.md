# Elo — módulo de lembretes

Lembrete diário discreto: a pessoa escolhe um horário e recebe a notificação **"Já marcou o de hoje?"**. Ao apertar **Tomei**, o app chama `marcarDoseDeHoje()` e o aviso do dia é cancelado.

## Estrutura

```text
app/
├── index.html                 # app de demonstração (botão Tomei + tela de lembretes + instalar app)
├── manifest.json              # nome neutro "Elo", ícones dos elos
├── sw.js                      # cache offline, aviso em segundo plano e clique na notificação
├── public/
│   ├── logo-icone.svg         # ícone: dois elos entrelaçados
│   └── icons/icon-192.png, icon-512.png
└── src/lembretes/
    ├── index.js               # marcarDoseDeHoje() e iniciarLembretes()
    ├── armazenamento.js       # estado no aparelho (localStorage)
    ├── notificacoes.js        # permissão, exibir, agendar, verificar
    └── tela.js                # tela para escolher o horário
```

## Como usar no app

```js
import { iniciarLembretes, marcarDoseDeHoje, montarTelaLembretes } from './src/lembretes/index.js';

iniciarLembretes('sw.js');                              // uma vez, ao abrir o app
montarTelaLembretes(document.getElementById('lembretes')); // tela do horário
botaoTomei.onclick = () => marcarDoseDeHoje();          // idempotente: pode ser chamada mais de uma vez no dia
```

`marcarDoseDeHoje()` devolve `{ ok, jaEstava, data }`.

## Privacidade

- A notificação mostra só "Elo" e "Já marcou o de hoje?". Nenhum texto, nome de app ou chave de armazenamento cita a doença ou o tratamento.
- O ícone é o dos elos do logo. **Não usar cruz**, que denuncia a condição na tela do celular.
- Os dados ficam só no aparelho (`localStorage`), com as últimas 90 datas marcadas.

## Limites das notificações em PWA

Navegadores não garantem avisos agendados com o app fechado. O módulo combina: aviso no horário com o app aberto, verificação ao voltar ao app (se passou do horário e não marcou, avisa na hora) e *periodic background sync* onde existir (Chrome/Android, app instalado). Para entrega garantida no horário exato, é preciso Web Push com servidor ou um app nativo (ex.: notificações locais do Capacitor); a troca fica restrita a `notificacoes.js`.

## Testar

1. Sirva a pasta `app/` por HTTPS ou `localhost` (ex.: `npx serve app`).
2. Escolha um horário, ative o lembrete e permita notificações.
3. Use **Testar aviso** para ver a notificação.
4. Aperte **Tomei** e confira que o aviso some e a tela mostra "já marcado ✓".

Se o app usar Vite ou similar, mova `sw.js` e `manifest.json` para `public/` e ajuste os caminhos.
