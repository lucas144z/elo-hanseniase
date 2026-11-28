import { ler, salvar, hoje } from './armazenamento.js';
import { agendar, verificar, fecharPendentes } from './notificacoes.js';
export { montarTelaLembretes } from './tela.js';

/** Chamada pelo app quando a pessoa aperta "Tomei". Pode ser chamada várias vezes no dia. */
export async function marcarDoseDeHoje() {
  const e = ler(), data = hoje(), jaEstava = e.registros.includes(data);
  if (!jaEstava) e.registros = [...e.registros, data].slice(-90);
  await salvar(e);
  await fecharPendentes(); // some o aviso de hoje, se estiver na tela
  agendar();               // próximo lembrete só amanhã
  return { ok: true, jaEstava, data };
}

let iniciado = false;

/**
 * Chamar uma vez ao abrir o app.
 * O service worker é registrado pelo vite-plugin-pwa (só no build); a parte de
 * lembretes dele entra pelo public/lembretes-sw.js (workbox.importScripts no vite.config.js).
 */
export async function iniciarLembretes() {
  if (iniciado) return;
  iniciado = true;
  if ('serviceWorker' in navigator) {
    // Sem await: no "npm run dev" não há service worker e o ready nunca resolve.
    navigator.serviceWorker.ready.then(async reg => {
      if ('periodicSync' in reg) await reg.periodicSync.register('verificar-lembrete', { minInterval: 3600000 }).catch(() => {});
      await salvar(ler()); // sincroniza a configuração com o service worker
    }).catch(() => {});
  }
  await verificar(); agendar();
  document.addEventListener('visibilitychange', () => { if (!document.hidden) { verificar(); agendar(); } });
}
