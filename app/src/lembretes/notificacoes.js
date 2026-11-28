import { ler, salvar, hoje, jaMarcadoHoje } from './armazenamento.js';

// Texto neutro: não cita a doença nem o tratamento.
const TITULO = 'Elo';
const CORPO = 'Já marcou o de hoje?';
const TAG = 'lembrete-diario';
const ICONE = '/icons/elo-192.png'; // elos do logo, sem cruz (pasta public/ do Vite)

export async function pedirPermissao() {
  if (!('Notification' in window)) return 'unsupported';
  return Notification.permission === 'default' ? Notification.requestPermission() : Notification.permission;
}

export async function mostrar() {
  if (!('Notification' in window) || Notification.permission !== 'granted') return false;
  const opcoes = { body: CORPO, icon: ICONE, badge: ICONE, tag: TAG, data: { url: './' } };
  const reg = 'serviceWorker' in navigator ? await navigator.serviceWorker.getRegistration() : null;
  if (reg) await reg.showNotification(TITULO, opcoes); else new Notification(TITULO, opcoes);
  return true;
}

export async function fecharPendentes() {
  const reg = 'serviceWorker' in navigator ? await navigator.serviceWorker.getRegistration() : null;
  if (reg) (await reg.getNotifications({ tag: TAG })).forEach(n => n.close());
}

const alvoDeHoje = hora => { const [h, m] = hora.split(':').map(Number), d = new Date(); d.setHours(h, m, 0, 0); return d; };

// Se já passou do horário e ainda não marcou (nem avisou) hoje, avisa agora.
export async function verificar() {
  const e = ler();
  if (!e.ativo || jaMarcadoHoje(e) || e.avisadoEm === hoje() || new Date() < alvoDeHoje(e.hora)) return;
  if (await mostrar()) { e.avisadoEm = hoje(); await salvar(e); }
}

let timer;
export function agendar() {
  clearTimeout(timer);
  const e = ler(); if (!e.ativo) return;
  const alvo = alvoDeHoje(e.hora);
  if (alvo <= new Date() || jaMarcadoHoje(e)) alvo.setDate(alvo.getDate() + 1);
  timer = setTimeout(async () => { await verificar(); agendar(); }, alvo - new Date());
}
