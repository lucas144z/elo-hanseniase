// Parte de lembretes do service worker (Rodrigo), importada pelo service worker que o
// vite-plugin-pwa gera no build (workbox.importScripts no vite.config.js).
// O cache offline fica com o Workbox; aqui só entram o aviso em segundo plano e o clique.
const CFG = 'elo-config', TAG = 'lembrete-diario', ICONE = '/icons/elo-192.png';
const hoje = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`; };

const lerCfg = async () => { const r = await (await caches.open(CFG)).match('config'); return r ? r.json() : null; };
const gravarCfg = async c => (await caches.open(CFG)).put('config', new Response(JSON.stringify(c)));

self.addEventListener('message', e => { if (e.data && e.data.tipo === 'config') e.waitUntil((async () => {
  const antiga = await lerCfg(); await gravarCfg({ ...e.data.config, avisado: antiga && antiga.avisado }); })()); });

async function checar() {
  const c = await lerCfg(); if (!c || !c.ativo || c.ultimo === hoje() || c.avisado === hoje()) return;
  const [h, m] = c.hora.split(':').map(Number), agora = new Date(), alvo = new Date(); alvo.setHours(h, m, 0, 0);
  if (agora < alvo) return;
  await self.registration.showNotification('Elo', { body: 'Já marcou o de hoje?', icon: ICONE, badge: ICONE, tag: TAG, data: { url: '/' } });
  await gravarCfg({ ...c, avisado: hoje() });
}
self.addEventListener('periodicsync', e => { if (e.tag === 'verificar-lembrete') e.waitUntil(checar()); });

self.addEventListener('notificationclick', e => {
  e.notification.close();
  e.waitUntil(clients.matchAll({ type: 'window', includeUncontrolled: true }).then(ws => ws.length ? ws[0].focus() : clients.openWindow('/')));
});
