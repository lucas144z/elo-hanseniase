import { ler, salvar, jaMarcadoHoje } from './armazenamento.js';
import { pedirPermissao, agendar, mostrar } from './notificacoes.js';

export function montarTelaLembretes(el) {
  const e = ler();
  el.innerHTML = `
    <section class="lembretes">
      <h2>Lembrete diário</h2>
      <label>Horário do lembrete <input type="time" id="l-hora" value="${e.hora}" required></label>
      <label class="l-sw"><input type="checkbox" id="l-ativo" ${e.ativo ? 'checked' : ''}> Ativar lembrete</label>
      <div class="l-bt"><button type="button" id="l-salvar">Salvar</button><button type="button" id="l-teste" class="sec">Testar aviso</button></div>
      <p id="l-status" role="status"></p>
    </section>`;
  const $ = id => el.querySelector(id), st = $('#l-status');
  const dizer = t => { st.textContent = t; };
  const resumo = () => `Hoje: ${jaMarcadoHoje() ? 'já marcado ✓' : 'ainda não marcado'}.`;
  dizer(resumo());

  $('#l-salvar').onclick = async () => {
    const hora = $('#l-hora').value, ativo = $('#l-ativo').checked;
    if (!hora) return dizer('Escolha um horário.');
    const novo = { ...ler(), hora, ativo, avisadoEm: null };
    let aviso = '';
    if (ativo && (await pedirPermissao()) !== 'granted') aviso = ' Ative as notificações do aparelho para receber o aviso.';
    await salvar(novo); agendar();
    dizer(ativo ? `Lembrete salvo para ${hora}.${aviso}` : 'Lembrete desativado.');
  };
  $('#l-teste').onclick = async () => {
    if ((await pedirPermissao()) !== 'granted') return dizer('Ative as notificações do aparelho para testar.');
    await mostrar(); dizer('Aviso enviado.');
  };
  return { atualizar: () => dizer(resumo()) };
}
