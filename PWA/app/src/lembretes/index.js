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

/** Chamar uma vez ao abrir o app. */
export async function iniciarLembretes(swUrl = 'sw.js') {
  if ('serviceWorker' in navigator) {
    try {
      const reg = await navigator.serviceWorker.register(swUrl);
      await navigator.serviceWorker.ready;
      if ('periodicSync' in reg) await reg.periodicSync.register('verificar-lembrete', { minInterval: 3600000 }).catch(() => {});
    } catch {}
  }
  await salvar(ler()); // sincroniza a configuração com o service worker
  await verificar(); agendar();
  document.addEventListener('visibilitychange', () => { if (!document.hidden) { verificar(); agendar(); } });
}
