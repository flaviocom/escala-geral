/**
 * O link compartilhável de cada escala (`#/e/<organização>/<escala>`), servido pelo produto.
 * É a MESMA tela pública de sempre (`App`), alimentada pelo servidor em vez dos arquivos do Pages.
 * Com `?previa=1`, mostra a prévia gravada por "Testar publicação" (só para quem está logado).
 */
import React, { useEffect, useState } from 'react'
import { Loader2 } from 'lucide-react'
import App from '../App'
import { carregarDados, paraShifts, type DadosPublicados } from '../dados/carregar'

export const VistaPublica: React.FC<{ org: string; escala: string; previa: boolean }> = ({ org, escala, previa }) => {
  const [dados, setDados] = useState<DadosPublicados | null>(null)
  const [erro, setErro] = useState<string | null>(null)

  useEffect(() => {
    const base = previa ? `/api/orgs/${org}/escalas/${escala}/previa/` : `/api/publico/${org}/${escala}/`
    setDados(null)
    // Achado na prova de 01/01/2027: trocar de uma escala para outra pelo link mantinha o erro da
    // anterior na tela ("não foi possível carregar…") até recarregar a página.
    setErro(null)
    carregarDados(base)
      .then((d) => {
        document.title = `${d.config.identidade.titulo} — ${d.config.identidade.subtitulo}`
        setDados(d)
      })
      .catch((e) => setErro(e instanceof Error ? e.message : String(e)))
  }, [org, escala, previa])

  if (erro) {
    return (
      <div className="mx-auto max-w-md p-8 text-center">
        <h1 className="text-lg font-bold text-slate-900">Não foi possível abrir esta escala</h1>
        <p className="mt-2 text-sm text-slate-600">Confira o link com quem administra a escala. {previa && 'A prévia só abre para quem está logado no painel.'}</p>
        <pre className="mt-4 whitespace-pre-wrap text-xs text-slate-400">{erro}</pre>
      </div>
    )
  }
  if (!dados) return <div className="p-8 text-sm text-slate-500"><Loader2 className="inline h-4 w-4 animate-spin" /> Carregando a escala…</div>
  return (
    <>
      {previa && <div className="sticky top-0 z-50 bg-amber-400 px-4 py-2 text-center text-sm font-bold text-amber-950">PRÉVIA — isto ainda não está no link público</div>}
      <App shifts={paraShifts(dados.turnos)} dados={dados} />
    </>
  )
}
