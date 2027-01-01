/**
 * Painel da ORGANIZAÇÃO (SOL-20261229-83): identidade e logotipo, fuso, administradores, cadastro
 * unificado de pessoas (telefone só no servidor) e as escalas — com criação a partir de modelos.
 */
import React, { useCallback, useEffect, useState } from 'react'
import { Copy, ExternalLink, Loader2, Plus, Save, Trash2, UserPlus } from 'lucide-react'
import { api, rotaPainel, quandoBR, type Catalogo, type EscalaResumo, type Organizacao, type PessoaCadastro } from './api'
import { Botao, Cartao, Erro, ir, mensagemDeErro } from './Produto'

/** Classes do campo de texto (lista de classes CSS, não prosa de tela). */
const campo = ['w-full', 'rounded-lg', 'border', 'border-slate-300', 'px-2.5', 'py-1.5', 'text-sm'].join(' ')

export const PainelOrg: React.FC<{ org: string }> = ({ org }) => {
  const [o, setO] = useState<Organizacao | null>(null)
  const [escalas, setEscalas] = useState<EscalaResumo[]>([])
  const [pessoas, setPessoas] = useState<PessoaCadastro[]>([])
  const [catalogo, setCatalogo] = useState<Catalogo | null>(null)
  const [erro, setErro] = useState<string | null>(null)
  const [aviso, setAviso] = useState<string | null>(null)
  const [ocupado, setOcupado] = useState(false)
  const [novaEscala, setNovaEscala] = useState({ nome: '', modelo: 'plantao-24h', pacote: 'neutro' })

  const carregar = useCallback(async () => {
    try {
      const [r, c, cat] = await Promise.all([
        api<{ organizacao: Organizacao; escalas: EscalaResumo[] }>('GET', `/api/orgs/${org}`),
        api<{ pessoas: PessoaCadastro[] }>('GET', `/api/orgs/${org}/cadastro`),
        api<Catalogo>('GET', '/api/modelos'),
      ])
      setO(r.organizacao); setEscalas(r.escalas); setPessoas(c.pessoas); setCatalogo(cat)
    } catch (e) { setErro(mensagemDeErro(e)) }
  }, [org])
  useEffect(() => { void carregar() }, [carregar])

  const executar = async (acao: () => Promise<unknown>, ok: string) => {
    setOcupado(true); setErro(null); setAviso(null)
    try { await acao(); setAviso(ok); await carregar() } catch (e) { setErro(mensagemDeErro(e)) } finally { setOcupado(false) }
  }

  if (!o) return <main className="p-8">{erro ? <Erro texto={erro} /> : <Loader2 className="h-5 w-5 animate-spin" />}</main>

  const salvarOrg = () => executar(() => api('PUT', `/api/orgs/${org}`, { nome: o.nome, fuso: o.fuso, identidade: o.identidade, admins: o.admins }), 'Organização salva.')
  const salvarCadastro = () => executar(() => api('PUT', `/api/orgs/${org}/cadastro`, { pessoas }), 'Cadastro salvo. Nomes e situação já valem no link de cada escala.')
  const criarEscala = () => executar(async () => {
    const r = await api<{ escala: { id: string } }>('POST', `/api/orgs/${org}/escalas`, novaEscala)
    ir(rotaPainel(`${org}/${r.escala.id}`))
  }, 'Escala criada.')

  const lerLogo = (arquivo: File | undefined) => {
    if (!arquivo) return
    if (arquivo.size > 300_000) { setErro('Use uma imagem de até 300 KB.'); return }
    const leitor = new FileReader()
    leitor.onload = () => setO({ ...o, identidade: { ...o.identidade, logo: String(leitor.result) } })
    leitor.readAsDataURL(arquivo)
  }
  const mudarPessoa = (i: number, parcial: Partial<PessoaCadastro>) => setPessoas(pessoas.map((p, k) => (k === i ? { ...p, ...parcial } : p)))

  return (
    <main className="mx-auto max-w-6xl space-y-5 px-4 py-8">
      <div className="flex flex-wrap items-center gap-3">
        {o.identidade.logo && <img src={o.identidade.logo} alt="" className="h-12 w-12 rounded-xl object-contain" />}
        <div>
          <a href={`#${rotaPainel()}`} className="text-xs font-semibold text-indigo-700 hover:underline" title="Voltar à lista de organizações">← Organizações</a>
          <h1 className="text-2xl font-extrabold text-slate-900">{o.nome}</h1>
        </div>
      </div>
      <Erro texto={erro} />
      {aviso && <div className="rounded-xl border border-green-200 bg-green-50 p-3 text-sm text-green-800">{aviso}</div>}

      <Cartao titulo="Escalas" subtitulo="Cada escala tem link, mensagens e agenda próprios." acao={null}>
        <div className="grid gap-3 md:grid-cols-2">
          {escalas.map((e) => (
            <div key={e.id} className="rounded-xl border border-slate-200 p-4">
              <div className="font-bold text-slate-900">{e.nome}</div>
              <div className="text-xs text-slate-500">{e.turnos} turnos · versão {e.versao} · publicada {quandoBR(e.publicadaEm)}</div>
              <div className="mt-3 flex flex-wrap gap-2">
                <Botao title="Gerar, publicar, mensagens, agenda e imagem" onClick={() => ir(rotaPainel(`${org}/${e.id}`))}>Administrar</Botao>
                <a href={`#/e/${org}/${e.id}`} title="Abre o link público" className="inline-flex items-center gap-1 rounded-xl border border-slate-300 px-3 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50"><ExternalLink className="h-4 w-4" /> Link</a>
                <button title="Copia o link para mandar à equipe" onClick={() => navigator.clipboard?.writeText(e.link).then(() => setAviso('Link copiado.'))} className="inline-flex items-center gap-1 rounded-xl border border-slate-300 px-3 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50"><Copy className="h-4 w-4" /> Copiar</button>
              </div>
            </div>
          ))}
        </div>
        <div className="mt-4 rounded-xl bg-slate-50 p-4">
          <div className="mb-2 text-sm font-bold text-slate-800">Nova escala a partir de um modelo</div>
          <div className="flex flex-wrap gap-2">
            <input className={`${campo} max-w-xs`} placeholder="Nome (opcional)" title="Nome da escala; vazio usa o nome do modelo" value={novaEscala.nome} onChange={(ev) => setNovaEscala({ ...novaEscala, nome: ev.target.value })} />
            <select className={`${campo} max-w-xs`} title="Modelo de dias, horários e vagas — tudo editável depois" value={novaEscala.modelo}
              onChange={(ev) => setNovaEscala({ ...novaEscala, modelo: ev.target.value, pacote: catalogo?.escalas.find((m) => m.id === ev.target.value)?.pacote ?? 'neutro' })}>
              {catalogo?.escalas.map((m) => <option key={m.id} value={m.id}>{m.nome}</option>)}
            </select>
            <select className={`${campo} max-w-[12rem]`} title="Formato das mensagens: neutro ou o da igreja (opcional)" value={novaEscala.pacote} onChange={(ev) => setNovaEscala({ ...novaEscala, pacote: ev.target.value })}>
              <option value="neutro">Mensagens neutras</option>
              <option value="igreja">Mensagens no formato da igreja</option>
            </select>
            <Botao title="Cria a escala" onClick={criarEscala} disabled={ocupado}><Plus className="h-4 w-4" /> Criar escala</Botao>
          </div>
          <p className="mt-2 text-xs text-slate-500">{catalogo?.escalas.find((m) => m.id === novaEscala.modelo)?.descricao}</p>
        </div>
      </Cartao>

      <Cartao titulo="Cadastro de pessoas" subtitulo="Um cadastro só para todas as escalas. Telefone, nome completo e como chamar ficam no servidor — o link público mostra só o nome de exibição."
        acao={<div className="flex gap-2">
          <Botao tom="secundario" title="Acrescenta uma linha" onClick={() => setPessoas([...pessoas, { nome: '', nomeCompleto: '', comoChamar: '', telefone: '', ativo: true, escalas: escalas.map((e) => e.id) }])}><UserPlus className="h-4 w-4" /> Pessoa</Botao>
          <Botao title="Grava o cadastro e atualiza o elenco das escalas" onClick={salvarCadastro} disabled={ocupado}><Save className="h-4 w-4" /> Salvar cadastro</Botao>
        </div>}>
        <div className="overflow-x-auto">
          <table className="w-full min-w-[56rem] text-sm">
            <thead><tr className="text-left text-xs uppercase tracking-wide text-slate-500">
              <th className="p-2">Nome de exibição</th><th className="p-2">Nome completo</th><th className="p-2">Como chamar</th><th className="p-2">WhatsApp</th><th className="p-2">Ativo</th><th className="p-2">Escalas</th><th />
            </tr></thead>
            <tbody>
              {pessoas.map((p, i) => (
                <tr key={p.id ?? `novo-${i}`} className="border-t border-slate-100">
                  <td className="p-1.5"><input className={campo} value={p.nome} title="Aparece no link público" onChange={(e) => mudarPessoa(i, { nome: e.target.value })} /></td>
                  <td className="p-1.5"><input className={campo} value={p.nomeCompleto} title="Privado" onChange={(e) => mudarPessoa(i, { nomeCompleto: e.target.value })} /></td>
                  <td className="p-1.5"><input className={campo} value={p.comoChamar} title="Usado nas mensagens ({nome})" onChange={(e) => mudarPessoa(i, { comoChamar: e.target.value })} /></td>
                  <td className="p-1.5"><input className={campo} inputMode="tel" value={p.telefone} title="Privado; recebe de verdade os lembretes, testes e avisos desta organização" onChange={(e) => mudarPessoa(i, { telefone: e.target.value })} />
                    {p.naoRecebe && <span title="A pessoa pediu, pelo link do rodapé, para não receber. Só ela pode voltar a receber, pelo mesmo link." className="mt-1 inline-block rounded-full bg-amber-100 px-2 py-0.5 text-xs text-amber-900">pediu para não receber</span>}</td>
                  <td className="p-1.5 text-center"><input type="checkbox" checked={p.ativo} title="Inativo não é escalado nem recebe mensagem" onChange={(e) => mudarPessoa(i, { ativo: e.target.checked })} /></td>
                  <td className="p-1.5">
                    <div className="flex flex-wrap gap-1">
                      {escalas.map((e) => (
                        <label key={e.id} title={`Participa de ${e.nome}`} className={`cursor-pointer rounded-full border px-2 py-0.5 text-xs ${p.escalas.includes(e.id) ? 'border-indigo-300 bg-indigo-50 text-indigo-800' : 'border-slate-200 text-slate-400'}`}>
                          <input type="checkbox" className="sr-only" checked={p.escalas.includes(e.id)} onChange={(ev) => mudarPessoa(i, { escalas: ev.target.checked ? [...p.escalas, e.id] : p.escalas.filter((x) => x !== e.id) })} />{e.nome}
                        </label>
                      ))}
                    </div>
                  </td>
                  <td className="p-1.5"><button title="Tira da lista (salve para valer). No link, a pessoa fica inativa." onClick={() => setPessoas(pessoas.filter((_, k) => k !== i))} className="rounded-lg p-1.5 text-slate-400 hover:bg-red-50 hover:text-red-600"><Trash2 className="h-4 w-4" /></button></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Cartao>

      <Cartao titulo="Identidade e administradores" acao={<Botao title="Grava identidade, fuso e administradores" onClick={salvarOrg} disabled={ocupado}><Save className="h-4 w-4" /> Salvar</Botao>}>
        <div className="grid gap-4 md:grid-cols-2">
          <div className="space-y-2">
            <label className="block text-sm">Nome<input className={campo} value={o.nome} onChange={(e) => setO({ ...o, nome: e.target.value })} /></label>
            <label className="block text-sm">Título nas telas e na imagem<input className={campo} value={o.identidade.titulo} onChange={(e) => setO({ ...o, identidade: { ...o.identidade, titulo: e.target.value } })} /></label>
            <label className="block text-sm">Subtítulo<input className={campo} value={o.identidade.subtitulo} onChange={(e) => setO({ ...o, identidade: { ...o.identidade, subtitulo: e.target.value } })} /></label>
            <div className="flex flex-wrap items-end gap-3">
              <label className="block text-sm">Cor<input type="color" className="block h-9 w-16" value={o.identidade.cor} title="Cor principal da imagem do mês" onChange={(e) => setO({ ...o, identidade: { ...o.identidade, cor: e.target.value } })} /></label>
              <label className="block text-sm">Logotipo<input type="file" accept="image/*" className="block text-xs" title="PNG ou JPG até 300 KB" onChange={(e) => lerLogo(e.target.files?.[0])} /></label>
              <label className="block text-sm">Fuso horário
                <select className={campo} value={o.fuso} title="Os lembretes saem no horário deste fuso" onChange={(e) => setO({ ...o, fuso: e.target.value })}>
                  {catalogo?.fusos.map((f) => <option key={f}>{f}</option>)}
                </select>
              </label>
            </div>
          </div>
          <div>
            <div className="mb-1 text-sm font-semibold text-slate-700">Administradores (entram pelo código no WhatsApp)</div>
            {o.admins.map((a, i) => (
              <div key={i} className="mb-1.5 flex gap-2">
                <input className={campo} value={a.nome} placeholder="Nome" onChange={(e) => setO({ ...o, admins: o.admins.map((x, k) => (k === i ? { ...x, nome: e.target.value } : x)) })} />
                <input className={campo} value={a.telefone} inputMode="tel" placeholder="WhatsApp" onChange={(e) => setO({ ...o, admins: o.admins.map((x, k) => (k === i ? { ...x, telefone: e.target.value } : x)) })} />
                <button title="Remove este administrador" onClick={() => setO({ ...o, admins: o.admins.filter((_, k) => k !== i) })} className="rounded-lg p-1.5 text-slate-400 hover:bg-red-50 hover:text-red-600"><Trash2 className="h-4 w-4" /></button>
              </div>
            ))}
            <Botao tom="secundario" title="Acrescenta um administrador" onClick={() => setO({ ...o, admins: [...o.admins, { nome: '', telefone: '' }] })}><UserPlus className="h-4 w-4" /> Administrador</Botao>
          </div>
        </div>
      </Cartao>
    </main>
  )
}
