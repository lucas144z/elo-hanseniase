const V = 'elo-v1', CFG = 'elo-config', TAG = 'lembrete-diario';
const ARQ = ['./', 'index.html', 'manifest.json', 'public/logo-icone.svg', 'public/icons/icon-192.png', 'public/icons/icon-512.png',
  'src/lembretes/index.js', 'src/lembretes/armazenamento.js', 'src/lembretes/notificacoes.js', 'src/lembretes/tela.js'];
const hoje = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`; };

self.addEventListener('install', e => e.waitUntil(caches.open(V).then(c => c.addAll(ARQ)).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== V && k !== CFG).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  e.respondWith(caches.match(e.request).then(r => r || fetch(e.request).catch(() => caches.match('index.html'))));
});

const lerCfg = async () => { const r = await (await caches.open(CFG)).match('config'); return r ? r.json() : null; };
const gravarCfg = async c => (await caches.open(CFG)).put('config', new Response(JSON.stringify(c)));

self.addEventListener('message', e => { if (e.data && e.data.tipo === 'config') e.waitUntil((async () => {
  const antiga = await lerCfg(); await gravarCfg({ ...e.data.config, avisado: antiga && antiga.avisado }); })()); });

async function checar() {
  const c = await lerCfg(); if (!c || !c.ativo || c.ultimo === hoje() || c.avisado === hoje()) return;
  const [h, m] = c.hora.split(':').map(Number), agora = new Date(), alvo = new Date(); alvo.setHours(h, m, 0, 0);
  if (agora < alvo) return;
  await self.registration.showNotification('Elo', { body: 'Já marcou o de hoje?', icon: 'public/icons/icon-192.png', badge: 'public/icons/icon-192.png', tag: TAG, data: { url: './' } });
  await gravarCfg({ ...c, avisado: hoje() });
}
self.addEventListener('periodicsync', e => { if (e.tag === 'verificar-lembrete') e.waitUntil(checar()); });

self.addEventListener('notificationclick', e => {
  e.notification.close();
  e.waitUntil(clients.matchAll({ type: 'window', includeUncontrolled: true }).then(ws => ws.length ? ws[0].focus() : clients.openWindow('./')));
});
