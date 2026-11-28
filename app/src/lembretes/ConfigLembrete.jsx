// Aba "Lembrete": usa a tela do módulo de lembretes do Rodrigo (tela.js) dentro do React
// e mostra o botão "Instalar app" quando o navegador permite instalar.
import { useEffect, useRef, useState } from 'react'
import { montarTelaLembretes } from './index.js'

let pedidoDeInstalacao = null // o navegador avisa uma vez só; guardamos fora do componente
window.addEventListener('beforeinstallprompt', (e) => {
  e.preventDefault()
  pedidoDeInstalacao = e
})

export default function ConfigLembrete() {
  const area = useRef(null)
  const [podeInstalar, setPodeInstalar] = useState(Boolean(pedidoDeInstalacao))

  useEffect(() => {
    montarTelaLembretes(area.current)
    const aoPoderInstalar = () => setPodeInstalar(true)
    window.addEventListener('beforeinstallprompt', aoPoderInstalar)
    return () => window.removeEventListener('beforeinstallprompt', aoPoderInstalar)
  }, [])

  async function instalar() {
    if (!pedidoDeInstalacao) return
    pedidoDeInstalacao.prompt()
    await pedidoDeInstalacao.userChoice
    pedidoDeInstalacao = null
    setPodeInstalar(false)
  }

  return (
    <div className="tela">
      <div ref={area} />
      {podeInstalar && (
        <button className="botao instalar" onClick={instalar}>Instalar app</button>
      )}
    </div>
  )
}
