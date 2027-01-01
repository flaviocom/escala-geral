/**
 * Painel de UMA escala (SOL-20261229-83): montar e publicar (o painel de sempre, publicando no
 * servidor), mensagens guiadas por objetivo com prévia, agenda dos envios e a imagem do mês.
 */
import React, { useCallback, useEffect, useMemo, useState } from 'react'
import { Ban, CalendarClock, Copy, Image as ImageIcon, Loader2, MessageSquare, Play, Save, Send, Sparkles, Wand2 } from 'lucide-react'
import { Admin } from '../admin/Admin'
import { definirDestinoServidor, type ResultadoServidor } from '../admin/destino-servidor'
import { definirEscopoRascunho } from '../admin/rascunho'
import { completarConfig, retratoPublicado, type DadosPublicados } from '../dados/carregar'
import type { Bloco, Pessoa } from '../dominio/tipos'
import { hojeSaoPaulo, mesDe, somarDias, type DataISO } from '../dominio/datas'
import { api, emDemonstracao, rotaPainel, quandoBR, ROTULO_ESTADO, type Catalogo, type Escala, type Lembrete, type PessoaCadastro, type RegistroSaida } from './api'
import { Botao, Cartao, Erro, ir, mensagemDeErro } from './Produto'

type Aba = 'montar' | 'mensagens' | 'agenda' | 'imagem'
const ABAS: { id: Aba; texto: string; icone: React.ElementType; dica: string }[] = [
  { id: 'montar', texto: 'Montar e publicar', icone: CalendarClock, dica: 'Pessoas, dias e horários, gerar, conferir, testar e publicar' },
  { id: 'mensagens', texto: 'Mensagens', icone: MessageSquare, dica: 'Textos dos lembretes, com objetivo e prévia' },
  { id: 'agenda', texto: 'Agenda e envios', icone: Send, dica: 'O que sai, quando, e o que já saiu' },
  { id: 'imagem', texto: 'Imagem do mês', icone: ImageIcon, dica: 'Imagem que vai ao grupo no último dia do mês' },
]
const DIAS = ['seg', 'ter', 'qua', 'qui', 'sex', 'sáb', 'dom']
const COBERTURA: Record<Lembrete['cobertura'], string> = { semana: 'Resumo da semana', turno: 'Lembrete do turno', alteracao: 'Aviso de alteração', mensal: 'Imagem do mês' }

interface Detalhe {
  escala: Escala
  link: string
  publicado: { 'pessoas.json': { pessoas: Pessoa[] }; 'blocos.json': { blocos: Bloco[] }; 'config.json': unknown }
}

export const PainelEscala: React.FC<{ org: string; escala: string; aba?: string }> = ({ org, escala, aba }) => {
  const [det, setDet] = useState<Detalhe | null>(null)
  const [erro, setErro] = useState<string | null>(null)
  const atual = (ABAS.find((a) => a.id === aba)?.id ?? 'montar') as Aba

  const carregar = useCallback(async () => {
    try { setDet(await api<Detalhe>('GET', `/api/orgs/${org}/escalas/${escala}`)) } catch (e) { setErro(mensagemDeErro(e)) }
  }, [org, escala])
  useEffect(() => { void carregar() }, [carregar])

  if (!det) return <main className="p-8">{erro ? <Erro texto={erro} /> : <Loader2 className="h-5 w-5 animate-spin" />}</main>
  return (
    <main className="mx-auto max-w-6xl space-y-4 px-4 py-6">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <a href={`#${rotaPainel(org)}`} className="text-xs font-semibold text-indigo-700 hover:underline" title="Voltar à organização">← Organização</a>
          <h1 className="text-2xl font-extrabold text-slate-900">{det.escala.nome}</h1>
          <p className="text-xs text-slate-500">Versão {det.escala.versao} · publicada {quandoBR(det.escala.publicadaEm)}</p>
        </div>
        <div className="flex gap-2">
          <a href={`#/e/${org}/${escala}`} title="Abre o link público desta escala" className="rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50">Ver link público</a>
          <Botao tom="secundario" title="Copia o link para mandar à equipe" onClick={() => navigator.clipboard?.writeText(det.link)}><Copy className="h-4 w-4" /> Copiar link</Botao>
        </div>
      </div>
      <nav className="flex flex-wrap gap-1 rounded-2xl border border-slate-200 bg-white p-1">
        {ABAS.map(({ id, texto, icone: Icone, dica }) => (
          <button key={id} title={dica} onClick={() => ir(rotaPainel(`${org}/${escala}/${id}`))}
            className={`inline-flex items-center gap-2 rounded-xl px-3 py-2 text-sm font-semibold transition ${atual === id ? 'bg-slate-900 text-white' : 'text-slate-600 hover:bg-slate-100'}`}>
            <Icone className="h-4 w-4" /> {texto}
          </button>
        ))}
      </nav>
      {atual === 'montar' && <Montar org={org} escala={escala} det={det} />}
      {atual === 'mensagens' && <Mensagens org={org} escala={escala} det={det} aoSalvar={carregar} />}
      {atual === 'agenda' && <Agenda org={org} escala={escala} det={det} />}
      {atual === 'imagem' && <ImagemMes org={org} escala={escala} det={det} aoSalvar={carregar} />}
    </main>
  )
}

const Montar: React.FC<{ org: string; escala: string; det: Detalhe }> = ({ org, escala, det }) => {
  const dados: DadosPublicados = useMemo(() => {
    definirEscopoRascunho(`${org}/${escala}`)
    definirDestinoServidor({
      rotulo: det.escala.nome,
      // SOL-20261231-63: "Ver o site" abre o link DESTA escala e o botão de sair volta à organização.
      linkDoSite: `#/e/${org}/${escala}`,
      aoSair: () => ir(rotaPainel(org)),
      publicar: async (arquivo, conteudo, mensagem, testar) => {
        try {
          const r = await api<ResultadoServidor>('POST', `/api/orgs/${org}/escalas/${escala}/publicar`, { arquivo, conteudo, mensagem, testar })
          // A prévia aberta da demonstração precisa da sessão de demonstração: mesma tela, rota `#/demo/e/...`.
          return emDemonstracao() && r.link ? { ...r, link: r.link.replace('#/e/', '#/demo/e/') } : r
        } catch (e) {
          return { ok: false, erro: mensagemDeErro(e), commits: [] }
        }
      },
    })
    return retratoPublicado(det.publicado['pessoas.json']?.pessoas ?? [], det.publicado['blocos.json']?.blocos ?? [], completarConfig(det.publicado['config.json'] as never))
  }, [org, escala, det])
  useEffect(() => () => definirDestinoServidor(null), [])
  return <div className="overflow-hidden rounded-2xl border border-slate-200"><Admin key={`${org}/${escala}`} dados={dados} /></div>
}

// ───────────────────────────── mensagens ─────────────────────────────
const Mensagens: React.FC<{ org: string; escala: string; det: Detalhe; aoSalvar: () => void }> = ({ org, escala, det, aoSalvar }) => {
  const [lembretes, setLembretes] = useState<Lembrete[]>(det.escala.lembretes)
  const [sel, setSel] = useState(0)
  const [catalogo, setCatalogo] = useState<Catalogo | null>(null)
  const [exemplos, setExemplos] = useState<{ pessoa: string; texto: string }[]>([])
  const [erros, setErros] = useState<string[]>([])
  const [erro, setErro] = useState<string | null>(null)
  const [aviso, setAviso] = useState<string | null>(null)
  const [ocupado, setOcupado] = useState<string | null>(null)
  const [cadastro, setCadastro] = useState<PessoaCadastro[]>([])
  const [destinoTeste, setDestinoTeste] = useState('')
  useEffect(() => { api<Catalogo>('GET', '/api/modelos').then(setCatalogo).catch(() => null) }, [])
  useEffect(() => { api<{ pessoas: PessoaCadastro[] }>('GET', `/api/orgs/${org}/cadastro`).then((c) => setCadastro(c.pessoas.filter((p) => p.telefone && p.ativo))).catch(() => null) }, [org])
  const lem = lembretes[sel]
  const original = det.escala.lembretes.find((l) => l.id === lem?.id)

  const mudar = (parcial: Partial<Lembrete>) => setLembretes(lembretes.map((l, i) => (i === sel ? { ...l, ...parcial } : l)))
  const mudarTexto = (texto: string) => {
    const base = original?.modelo
    // Trocar o texto guarda o anterior no histórico e sobe a versão (rastro para voltar atrás).
    if (base && texto !== base.texto) mudar({ modelo: { ...lem.modelo, texto, versao: base.versao + 1, historico: [...base.historico, { texto: base.texto, versao: base.versao }].slice(-20) } })
    else if (base) mudar({ modelo: { ...base } })
  }

  const previa = async (alvo = lem) => {
    setOcupado('previa'); setErro(null)
    try {
      const r = await api<{ ok: boolean; erros: string[]; exemplos: { pessoa: string; texto: string }[] }>('POST', `/api/orgs/${org}/escalas/${escala}/mensagens/previa`, { lembrete: alvo })
      setErros(r.erros); setExemplos(r.exemplos)
    } catch (e) { setErro(mensagemDeErro(e)) } finally { setOcupado(null) }
  }
  const sugerir = async () => {
    setOcupado('sugerir'); setErro(null)
    try {
      const r = await api<{ texto: string; erros: string[]; origem: string }>('POST', `/api/orgs/${org}/escalas/${escala}/mensagens/sugerir`,
        { objetivo: lem.modelo.objetivo, tamanho: lem.modelo.tamanho, cobertura: lem.cobertura, atual: lem.modelo.texto })
      mudarTexto(r.texto)
      setAviso(r.origem === 'motor' ? 'Sugestão do motor de IA. Revise antes de salvar.' : 'Sugestão montada por regras (motor de IA não configurado). Revise antes de salvar.')
      await previa({ ...lem, modelo: { ...lem.modelo, texto: r.texto } })
    } catch (e) { setErro(mensagemDeErro(e)) } finally { setOcupado(null) }
  }
  const salvar = async () => {
    setOcupado('salvar'); setErro(null); setAviso(null)
    try { await api('PUT', `/api/orgs/${org}/escalas/${escala}`, { lembretes }); setAviso('Mensagens salvas.'); aoSalvar() } catch (e) { setErro(mensagemDeErro(e)) } finally { setOcupado(null) }
  }
  const testar = async () => {
    setOcupado('testar'); setErro(null)
    try {
      const r = await api<{ envio: RegistroSaida }>('POST', `/api/orgs/${org}/escalas/${escala}/testar-envio`, destinoTeste ? { lembrete: lem.id, pessoa: destinoTeste } : { lembrete: lem.id })
      const quem = destinoTeste ? cadastro.find((p) => p.id === destinoTeste)?.nome ?? 'a pessoa' : 'o seu WhatsApp'
      setAviso(`Teste para ${quem}: ${ROTULO_ESTADO[r.envio.estado]}${r.envio.motivo ? ` (${r.envio.motivo})` : ''}.`)
    } catch (e) { setErro(mensagemDeErro(e)) } finally { setOcupado(null) }
  }
  const usarModelo = (id: string) => catalogo && mudar({ modelo: { ...lem.modelo, texto: catalogo.mensagens[id].texto, padrao: id } })

  if (!lem) return <Cartao><p className="text-sm text-slate-500">Esta escala não tem lembretes.</p></Cartao>
  return (
    <div className="grid gap-4 lg:grid-cols-[16rem,1fr]">
      <Cartao titulo="Lembretes">
        <ul className="space-y-1">
          {lembretes.map((l, i) => (
            <li key={l.id}>
              <button title={COBERTURA[l.cobertura]} onClick={() => { setSel(i); setExemplos([]); setErros([]) }}
                className={`flex w-full items-center justify-between rounded-xl px-3 py-2 text-left text-sm ${i === sel ? 'bg-slate-900 text-white' : 'hover:bg-slate-100'}`}>
                <span>{l.nome}</span><span className={`rounded-full px-2 text-xs ${l.ativo ? 'bg-green-500 text-white' : 'bg-slate-200 text-slate-600'}`}>{l.ativo ? 'ligado' : 'desligado'}</span>
              </button>
            </li>
          ))}
        </ul>
      </Cartao>
      <div className="space-y-4">
        <Cartao titulo={lem.nome} subtitulo={COBERTURA[lem.cobertura]} acao={
          <div className="flex flex-wrap gap-2">
            <select value={destinoTeste} onChange={(e) => setDestinoTeste(e.target.value)} title="Quem recebe o teste: você ou uma pessoa do cadastro desta organização (com WhatsApp)" className="rounded-xl border border-slate-300 px-2 py-1.5 text-sm">
              <option value="">Para o meu WhatsApp</option>
              {cadastro.map((p) => <option key={p.id} value={p.id} disabled={p.naoRecebe}>{p.nome}{p.naoRecebe ? ' (pediu para não receber)' : ''}</option>)}
            </select>
            <Botao tom="secundario" title="Manda UMA mensagem de teste de verdade para quem foi escolhido ao lado" onClick={testar} disabled={!!ocupado}>{ocupado === 'testar' ? <Loader2 className="h-4 w-4 animate-spin" /> : <Send className="h-4 w-4" />} Enviar teste</Botao>
            <Botao title="Grava todos os lembretes desta escala" onClick={salvar} disabled={!!ocupado}>{ocupado === 'salvar' ? <Loader2 className="h-4 w-4 animate-spin" /> : <Save className="h-4 w-4" />} Salvar</Botao>
          </div>}>
          <div className="grid gap-3 sm:grid-cols-4">
            <label className="text-sm"><span className="block font-medium">Ligado</span><input type="checkbox" checked={lem.ativo} title="Liga ou desliga este lembrete" onChange={(e) => mudar({ ativo: e.target.checked })} /></label>
            <label className="text-sm"><span className="block font-medium">Horário</span><input type="time" value={lem.hora} title="Horário no fuso da organização" onChange={(e) => mudar({ hora: e.target.value })} className="rounded-lg border border-slate-300 px-2 py-1" /></label>
            {lem.cobertura === 'turno' && <label className="text-sm"><span className="block font-medium">Dias antes</span><input type="number" min={0} max={14} value={lem.antecedencia} title="1 = véspera" onChange={(e) => mudar({ antecedencia: Number(e.target.value) })} className="w-20 rounded-lg border border-slate-300 px-2 py-1" /></label>}
            {lem.cobertura === 'semana' && (
              <div className="text-sm sm:col-span-2"><span className="block font-medium">Dias de envio</span>
                <div className="flex flex-wrap gap-1">{DIAS.map((d, i) => (
                  <button key={d} title={`Enviar na ${d}`} onClick={() => mudar({ dias: lem.dias.includes(i + 1) ? lem.dias.filter((x) => x !== i + 1) : [...lem.dias, i + 1].sort() })}
                    className={`rounded-lg border px-2 py-1 text-xs ${lem.dias.includes(i + 1) ? 'border-slate-900 bg-slate-900 text-white' : 'border-slate-300'}`}>{d}</button>))}
                </div>
              </div>
            )}
          </div>
          <div className="mt-4 rounded-xl border border-indigo-100 bg-indigo-50/60 p-3">
            <label className="block text-sm font-semibold text-indigo-900">Objetivo e tom da mensagem
              <textarea rows={2} value={lem.modelo.objetivo} maxLength={1000} title="Descreva o que a mensagem precisa dizer e o tom (ex.: formal, acolhedor, da igreja)"
                onChange={(e) => mudar({ modelo: { ...lem.modelo, objetivo: e.target.value } })} className="mt-1 w-full rounded-lg border border-indigo-200 bg-white px-2.5 py-1.5 text-sm font-normal" />
            </label>
            <div className="mt-2 flex flex-wrap items-center gap-2">
              <select value={lem.modelo.tamanho} title="Tamanho da sugestão" onChange={(e) => mudar({ modelo: { ...lem.modelo, tamanho: e.target.value as Lembrete['modelo']['tamanho'] } })} className="rounded-lg border border-indigo-200 px-2 py-1 text-sm">
                <option value="curto">Curta</option><option value="medio">Média</option><option value="longo">Longa</option>
              </select>
              <Botao title="Escreve um texto a partir do objetivo; você revisa antes de salvar" onClick={sugerir} disabled={!!ocupado}>{ocupado === 'sugerir' ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />} Sugerir texto</Botao>
              <select value="" title="Começar de um modelo pronto" onChange={(e) => e.target.value && usarModelo(e.target.value)} className="rounded-lg border border-indigo-200 px-2 py-1 text-sm">
                <option value="">Usar modelo pronto…</option>
                {catalogo && Object.entries(catalogo.mensagens).map(([id, m]) => <option key={id} value={id}>{m.nome}</option>)}
              </select>
            </div>
          </div>
          <label className="mt-4 block text-sm font-semibold">Texto (variáveis entre chaves)
            <textarea rows={10} value={lem.modelo.texto} onChange={(e) => mudarTexto(e.target.value)} title="As variáveis são preenchidas pessoa por pessoa no envio"
              className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 font-mono text-sm" />
          </label>
          <div className="mt-2 flex flex-wrap gap-1">
            {catalogo && Object.entries(catalogo.variaveis).map(([v, d]) => (
              <button key={v} title={d} onClick={() => mudarTexto(`${lem.modelo.texto}{${v}}`)} className="rounded-full bg-slate-100 px-2 py-0.5 font-mono text-xs text-slate-700 hover:bg-slate-200">{`{${v}}`}</button>
            ))}
          </div>
          <div className="mt-3 flex flex-wrap items-center gap-2">
            <Botao tom="secundario" title="Preenche o texto com pessoas e turnos reais desta escala" onClick={() => previa()} disabled={!!ocupado}>{ocupado === 'previa' ? <Loader2 className="h-4 w-4 animate-spin" /> : <Wand2 className="h-4 w-4" />} Ver prévia</Botao>
            <span className="text-xs text-slate-500">Versão {lem.modelo.versao}{lem.modelo.historico.length ? ` · ${lem.modelo.historico.length} versão(ões) anterior(es) guardada(s)` : ''}</span>
          </div>
          <div className="mt-3 space-y-2">
            <Erro texto={erro} />
            {aviso && <div className="rounded-xl border border-green-200 bg-green-50 p-3 text-sm text-green-800">{aviso}</div>}
            {erros.length > 0 && <Erro texto={`Corrija antes de salvar: ${erros.join('; ')}`} />}
          </div>
        </Cartao>
        {exemplos.length > 0 && (
          <Cartao titulo="Prévia" subtitulo="Como a mensagem chega, com dados desta escala">
            <div className="grid gap-3 md:grid-cols-3">
              {exemplos.map((ex, i) => (
                <div key={i} className="rounded-2xl bg-[#e7f8dc] p-3 text-sm shadow-inner">
                  <div className="mb-1 text-xs font-semibold text-slate-500">para {ex.pessoa}</div>
                  <pre className="whitespace-pre-wrap font-sans text-slate-900">{ex.texto}</pre>
                </div>
              ))}
            </div>
          </Cartao>
        )}
      </div>
    </div>
  )
}

// ───────────────────────────── agenda ─────────────────────────────
interface AgendaResp {
  proximos: { quando: string; lembrete: string; tipo: string; pessoas?: number; mes?: string; cancelado?: boolean }[]
  enviados: RegistroSaida[]
  pendencias: { pessoa: string; entrou: number; saiu: number; desde: number }[]
  envio: { modo: string; demo: boolean; limiteDiario: number; usadasHoje: number }
}

const Agenda: React.FC<{ org: string; escala: string; det: Detalhe }> = ({ org, escala }) => {
  const [ag, setAg] = useState<AgendaResp | null>(null)
  const [quando, setQuando] = useState(() => `${somarDias(hojeSaoPaulo(), 1)}T18:00`)
  const [simulado, setSimulado] = useState<RegistroSaida[] | null>(null)
  const [erro, setErro] = useState<string | null>(null)
  const carregar = useCallback(() => api<AgendaResp>('GET', `/api/orgs/${org}/escalas/${escala}/agenda`).then(setAg).catch((e) => setErro(mensagemDeErro(e))), [org, escala])
  useEffect(() => { void carregar() }, [carregar])
  const simular = async () => {
    setErro(null)
    try { setSimulado((await api<{ mensagens: RegistroSaida[] }>('POST', `/api/orgs/${org}/escalas/${escala}/agenda/simular`, { quando })).mensagens) } catch (e) { setErro(mensagemDeErro(e)) }
  }
  return (
    <div className="space-y-4">
      <Erro texto={erro} />
      {ag && (
        <div className={`rounded-xl border p-3 text-sm ${ag.envio.modo === 'real' ? 'border-green-200 bg-green-50 text-green-900' : 'border-slate-200 bg-white text-slate-700'}`}
          title="Regras de envio desta organização">
          {ag.envio.modo === 'real' ? (
            <>
              📤 <strong>Envio real ligado.</strong> As mensagens vão de verdade para as pessoas cadastradas nesta organização e para o grupo da escala; número fora do cadastro não recebe.
              Hoje: <strong>{ag.envio.usadasHoje} de {ag.envio.limiteDiario}</strong> mensagens do limite diário{ag.envio.usadasHoje >= ag.envio.limiteDiario ? ' — limite atingido: o resto do dia fica registrado como bloqueado' : ''}.
              Nada automático sai entre 22h e 6h; cada pessoa pode pedir para não receber pelo link no rodapé.
            </>
          ) : (
            <>🧪 <strong>{ag.envio.demo ? 'Demonstração' : 'Envio real desligado neste servidor'}:</strong> nenhuma mensagem sai; todas ficam registradas como simuladas.</>
          )}
        </div>
      )}
      <Cartao titulo="Simular agendador" subtitulo="Escolha um dia e hora: mostra o que sairia naquele momento, sem enviar nada.">
        <div className="flex flex-wrap gap-2">
          <input type="datetime-local" value={quando} onChange={(e) => setQuando(e.target.value)} title="Dia e hora, no fuso da organização" className="rounded-xl border border-slate-300 px-3 py-2" />
          <Botao title="Roda o agendador naquele momento, em modo simulado" onClick={simular}><Play className="h-4 w-4" /> Simular</Botao>
        </div>
        {simulado && (simulado.length === 0 ? <p className="mt-3 text-sm text-slate-500">Nada sairia neste momento.</p> : (
          <ul className="mt-3 space-y-2">{simulado.map((m, i) => (
            <li key={i} className="rounded-xl bg-slate-50 p-3 text-sm"><div className="text-xs text-slate-500">{m.tipo} → {m.destino}{m.imagem ? ' · com imagem' : ''}</div><pre className="whitespace-pre-wrap font-sans">{m.texto}</pre></li>))}
          </ul>))}
      </Cartao>
      <Cartao titulo="Próximos envios (14 dias)">
        <ul className="divide-y divide-slate-100 text-sm">
          {ag?.proximos.map((p, i) => (
            <li key={i} className="flex flex-wrap justify-between gap-2 py-2"><span>{quandoBR(`${p.quando}:00-03:00`)} · <strong>{p.lembrete}</strong> · {p.tipo}</span>
              <span className="text-slate-500">{p.pessoas ? `${p.pessoas} pessoa(s)` : p.mes}{p.cancelado ? ' · cancelado' : ''}</span></li>))}
          {ag?.proximos.length === 0 && <li className="py-2 text-slate-500">Nada agendado. Ligue lembretes na aba Mensagens e publique turnos futuros.</li>}
        </ul>
      </Cartao>
      {ag && ag.pendencias.length > 0 && (
        <Cartao titulo="Avisos de alteração aguardando" subtitulo="Saem 5 minutos depois da última publicação, nunca entre 22h e 6h.">
          <ul className="text-sm">{ag.pendencias.map((p) => <li key={p.pessoa}>{p.pessoa}: +{p.entrou} / −{p.saiu} turno(s)</li>)}</ul>
        </Cartao>
      )}
      <Cartao titulo="Histórico de envios" acao={<Botao tom="secundario" title="Atualiza" onClick={carregar}>Atualizar</Botao>}>
        <ul className="max-h-96 space-y-2 overflow-auto text-sm">
          {ag?.enviados.map((m, i) => (
            <li key={i} className="rounded-xl bg-slate-50 p-3"><div className="flex flex-wrap gap-2 text-xs text-slate-500"><span className="font-semibold">{m.tipo}</span><span>→ {m.destino}</span><span>{quandoBR(m.em)}</span><span>{ROTULO_ESTADO[m.estado]}</span></div>
              <pre className="whitespace-pre-wrap font-sans">{m.texto}</pre></li>))}
          {ag?.enviados.length === 0 && <li className="text-slate-500">Nenhum envio registrado.</li>}
        </ul>
      </Cartao>
    </div>
  )
}

// ───────────────────────────── imagem do mês ─────────────────────────────
const ImagemMes: React.FC<{ org: string; escala: string; det: Detalhe; aoSalvar: () => void }> = ({ org, escala, det, aoSalvar }) => {
  const proximo = mesDe(somarDias(`${mesDe(hojeSaoPaulo())}-28` as DataISO, 5))
  const [mes, setMes] = useState(proximo)
  const [grupo, setGrupo] = useState(det.escala.grupo)
  const [erro, setErro] = useState<string | null>(null)
  const [aviso, setAviso] = useState<string | null>(null)
  const [chave, setChave] = useState(0)
  const cancelado = det.escala.mensal?.cancelados?.includes(mes)
  const alternar = async () => {
    setErro(null)
    try { await api('POST', `/api/orgs/${org}/escalas/${escala}/mensal`, { mes, cancelar: !cancelado }); setAviso(cancelado ? 'Envio reativado.' : 'Envio deste mês cancelado.'); aoSalvar() } catch (e) { setErro(mensagemDeErro(e)) }
  }
  const salvarGrupo = async () => {
    setErro(null)
    try { await api('PUT', `/api/orgs/${org}/escalas/${escala}`, { grupo }); setAviso('Grupo salvo.'); aoSalvar() } catch (e) { setErro(mensagemDeErro(e)) }
  }
  const mensal = det.escala.lembretes.find((l) => l.cobertura === 'mensal')
  return (
    <div className="grid gap-4 lg:grid-cols-[22rem,1fr]">
      <Cartao titulo="Envio mensal ao grupo" subtitulo={`No último dia do mês às ${mensal?.hora ?? '18:00'}; prévia aos administradores na véspera.`}>
        <div className="space-y-3 text-sm">
          <p>Lembrete mensal: <strong>{mensal?.ativo ? 'ligado' : 'desligado'}</strong> (ligue na aba Mensagens).</p>
          <label className="block">Mês<input type="month" value={mes} onChange={(e) => { setMes(e.target.value); setChave(chave + 1) }} className="mt-1 block rounded-lg border border-slate-300 px-2 py-1" /></label>
          <Botao tom={cancelado ? 'secundario' : 'perigo'} title={cancelado ? 'Volta a enviar este mês' : 'Não envia a imagem deste mês ao grupo'} onClick={alternar}><Ban className="h-4 w-4" /> {cancelado ? 'Reativar envio' : 'Cancelar envio deste mês'}</Botao>
          <label className="block">Grupo do WhatsApp (identificador @g.us)<input value={grupo} onChange={(e) => setGrupo(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-2 py-1 font-mono text-xs" title="Identificador do grupo; o envio a grupos segue bloqueado até o dono liberar" /></label>
          <Botao tom="secundario" title="Grava o destino do grupo" onClick={salvarGrupo}><Save className="h-4 w-4" /> Salvar grupo</Botao>
          <Erro texto={erro} />
          {aviso && <div className="rounded-xl border border-green-200 bg-green-50 p-3 text-green-800">{aviso}</div>}
        </div>
      </Cartao>
      <Cartao titulo="Imagem gerada" subtitulo="É esta imagem que sai no envio mensal.">
        <img key={chave} src={`/api/orgs/${org}/escalas/${escala}/imagem?mes=${mes}&v=${chave}`} alt={`Escala de ${mes}`} className="w-full rounded-xl border border-slate-200" />
      </Cartao>
    </div>
  )
}
