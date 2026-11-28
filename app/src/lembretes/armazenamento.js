// Estado do lembrete guardado só no aparelho (localStorage). Chaves com nomes neutros.
const CHAVE = 'elo:lembretes';
const PADRAO = { ativo: false, hora: '20:00', registros: [], avisadoEm: null };

export const hoje = (d = new Date()) =>
  `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;

export function ler() {
  try { return { ...PADRAO, ...JSON.parse(localStorage.getItem(CHAVE) || '{}') }; }
  catch { return { ...PADRAO }; }
}

export const jaMarcadoHoje = (e = ler()) => e.registros.includes(hoje());

export async function salvar(e) {
  try { localStorage.setItem(CHAVE, JSON.stringify(e)); } catch {}
  // Espelha o necessário no service worker, que não enxerga o localStorage.
  const reg = 'serviceWorker' in navigator ? await navigator.serviceWorker.getRegistration() : null;
  if (reg && reg.active) reg.active.postMessage({ tipo: 'config', config: { ativo: e.ativo, hora: e.hora, ultimo: e.registros.at(-1) || null } });
}
