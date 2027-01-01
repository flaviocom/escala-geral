/**
 * O PRODUTO escala-geral (SOL-20261229-83): página inicial, demonstração, entrada por código no
 * WhatsApp e o painel de várias organizações. Roda quando o site é servido pelo servidor do produto;
 * no GitHub Pages o site antigo continua igual (ver `main.tsx`).
 *
 * Nenhum nome de cliente mora aqui: os exemplos da demonstração vêm do servidor, como dado.
 */
import React, { useCallback, useEffect, useState } from 'react'
import { ArrowRight, Building2, CalendarDays, Image as ImageIcon, Loader2, LogIn, LogOut, MessageSquare, Plus, RefreshCw, ShieldCheck, Smartphone, Users } from 'lucide-react'
import { api, ErroApi, rotaPainel, quandoBR, ROTULO_ESTADO, type OrgResumo, type RegistroSaida, type Sessao } from './api'
import { PainelOrg } from './PainelOrg'
import { PainelEscala } from './PainelEscala'
import { VistaPublica } from './VistaPublica'

export function rotaAtual(): string[] {
  return location.hash.replace(/^#\/?/, '').split('?')[0].split('/').filter(Boolean)
}

export const ir = (caminho: string) => { location.hash = caminho }

const Botao: React.FC<React.ButtonHTMLAttributes<HTMLButtonElement> & { tom?: 'primario' | 'secundario' | 'perigo' }> = ({ tom = 'primario', className = '', ...p }) => (
  <button
    {...p}
    title={p.title}
    className={`inline-flex items-center justify-center gap-2 rounded-xl px-4 py-2.5 text-sm font-semibold transition active:scale-[.98] disabled:opacity-50 disabled:cursor-not-allowed ${
      tom === 'primario' ? 'bg-slate-900 text-white hover:bg-slate-700' : tom === 'perigo' ? 'bg-red-600 text-white hover:bg-red-700' : 'border border-slate-300 bg-white text-slate-800 hover:bg-slate-50'
    } ${className}`}
  />
)
export { Botao }

export const Cartao: React.FC<{ titulo?: string; subtitulo?: string; children: React.ReactNode; acao?: React.ReactNode }> = ({ titulo, subtitulo, children, acao }) => (
  <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
    {(titulo || acao) && (
      <div className="mb-4 flex flex-wrap items-start justify-between gap-3">
        <div>
          {titulo && <h2 className="text-base font-bold text-slate-900">{titulo}</h2>}
          {subtitulo && <p className="mt-0.5 text-sm text-slate-500">{subtitulo}</p>}
        </div>
        {acao}
      </div>
    )}
    {children}
  </section>
)

export const Erro: React.FC<{ texto: string | null }> = ({ texto }) =>
  texto ? <div role="alert" className="rounded-xl border border-red-200 bg-red-50 p-3 text-sm text-red-800">{texto}</div> : null

export const Topo: React.FC<{ sessao?: Sessao | null; aoSair?: () => void }> = ({ sessao, aoSair }) => (
  <header className="sticky top-0 z-20 border-b border-slate-200 bg-white/90 backdrop-blur">
    <div className="mx-auto flex max-w-6xl items-center justify-between gap-3 px-4 py-3">
      <a href="#/" title="Página inicial do escala-geral" className="flex items-center gap-2 font-extrabold tracking-tight text-slate-900">
        <CalendarDays className="h-5 w-5 text-indigo-600" /> escala-geral
      </a>
      <nav className="flex items-center gap-2 text-sm">
        <a href="#/demo" title="Demonstração funcional, com dados de exemplo" className="rounded-lg px-3 py-1.5 font-medium text-slate-600 hover:bg-slate-100">Demonstração</a>
        <a href="#/admin" title="Painel de quem administra as escalas" className="rounded-lg px-3 py-1.5 font-medium text-slate-600 hover:bg-slate-100">Painel</a>
        {sessao?.ativa && aoSair && (
          <button title="Encerra a sessão neste aparelho" onClick={aoSair} className="inline-flex items-center gap-1 rounded-lg px-3 py-1.5 font-medium text-slate-600 hover:bg-slate-100">
            <LogOut className="h-4 w-4" /> Sair
          </button>
        )}
      </nav>
    </div>
  </header>
)

// ───────────────────────────── página inicial ─────────────────────────────
const RECURSOS = [
  { icone: Building2, titulo: 'Várias organizações', texto: 'Cada organização com identidade, logotipo, fuso, administradores e pessoas próprias — isoladas entre si.' },
  { icone: CalendarDays, titulo: 'Qualquer tipo de escala', texto: 'Modelos prontos (portaria, som, plantão 24 h, equipe, eventos) e tudo configurável: dias, horários exatos, virada da meia-noite, vagas por turno.' },
  { icone: ShieldCheck, titulo: 'Geração com conferência', texto: 'O motor distribui com equilíbrio e uma segunda régua independente confere cada regra antes de publicar.' },
  { icone: Smartphone, titulo: 'Entrada por código no WhatsApp', texto: 'Sem senha: código de 6 dígitos no WhatsApp e sessão de 30 dias por aparelho.' },
  { icone: MessageSquare, titulo: 'Lembretes automáticos', texto: 'Véspera às 18h, resumo de segunda às 8h e aviso só a quem teve o turno alterado — com 5 min de espera e silêncio das 22h às 6h.' },
  { icone: ImageIcon, titulo: 'Imagem do mês no grupo', texto: 'No último dia do mês, a imagem da escala seguinte vai ao grupo; na véspera, a prévia chega aos administradores, com opção de cancelar.' },
  { icone: Users, titulo: 'Cadastro privado', texto: 'Nome completo, telefone e "como gosta de ser chamado" ficam só no servidor. O link público mostra apenas o nome de exibição.' },
  { icone: RefreshCw, titulo: 'Rascunho, prévia e publicação', texto: '"Testar publicação" mostra a prévia sem mexer no que está no ar. Cada publicação fica guardada, numerada.' },
]

export const Inicio: React.FC<{ versao: string }> = ({ versao }) => (
  <div className="min-h-screen bg-slate-50">
    <Topo />
    <main>
      <section className="mx-auto max-w-6xl px-4 pb-10 pt-14">
        <p className="text-sm font-bold uppercase tracking-widest text-indigo-600">Escalas de turnos, sem planilha</p>
        <h1 className="mt-3 max-w-3xl text-4xl font-extrabold leading-tight tracking-tight text-slate-900 sm:text-5xl">
          Monte, publique e avise a equipe — de qualquer escala, em qualquer organização.
        </h1>
        <p className="mt-4 max-w-2xl text-lg text-slate-600">
          Igrejas, portarias, equipes de trabalho, eventos e plantões. Um link para cada escala, lembretes no WhatsApp e
          uma conferência que não deixa publicar escala com regra quebrada.
        </p>
        <div className="mt-7 flex flex-wrap gap-3">
          <Botao title="Abre a demonstração com dados de exemplo" onClick={() => ir('/demo')}>Ver a demonstração <ArrowRight className="h-4 w-4" /></Botao>
          <Botao tom="secundario" title="Entrar com o número do WhatsApp" onClick={() => ir('/admin')}><LogIn className="h-4 w-4" /> Entrar no painel</Botao>
        </div>
      </section>
      <section className="mx-auto grid max-w-6xl gap-4 px-4 pb-14 sm:grid-cols-2 lg:grid-cols-4">
        {RECURSOS.map(({ icone: Icone, titulo, texto }) => (
          <div key={titulo} className="rounded-2xl border border-slate-200 bg-white p-5 transition hover:-translate-y-0.5 hover:shadow-md">
            <Icone className="h-6 w-6 text-indigo-600" />
            <h3 className="mt-3 font-bold text-slate-900">{titulo}</h3>
            <p className="mt-1 text-sm leading-relaxed text-slate-600">{texto}</p>
          </div>
        ))}
      </section>
      <section className="border-t border-slate-200 bg-white">
        <div className="mx-auto max-w-6xl px-4 py-10">
          <h2 className="text-xl font-bold text-slate-900">Como funciona</h2>
          <ol className="mt-4 grid gap-4 sm:grid-cols-4">
            {['Crie a organização e escolha um modelo de escala.', 'Cadastre as pessoas (o telefone fica só no servidor).', 'Gere, confira e teste a publicação.', 'Publique: o link fica no ar e os lembretes saem sozinhos.'].map((t, i) => (
              <li key={t} className="rounded-xl bg-slate-50 p-4 text-sm text-slate-700"><span className="mb-2 block text-2xl font-extrabold text-indigo-600">{i + 1}</span>{t}</li>
            ))}
          </ol>
        </div>
      </section>
    </main>
    <footer className="mx-auto max-w-6xl px-4 py-6 text-xs text-slate-400" title="Versão publicada (commit)">escala-geral · versão {versao}</footer>
  </div>
)

// ───────────────────────────── demonstração ─────────────────────────────
interface DemoOrg { id: string; nome: string; escalas: { id: string; nome: string; link: string; turnos: number }[] }

export const Demo: React.FC = () => {
  const [orgs, setOrgs] = useState<DemoOrg[] | null>(null)
  const [mensagens, setMensagens] = useState<RegistroSaida[]>([])
  const [erro, setErro] = useState<string | null>(null)
  const [ocupado, setOcupado] = useState(false)

  const carregar = useCallback(async () => {
    setErro(null)
    try {
      await api('POST', '/api/demo/entrar')
      const lista = await api<{ organizacoes: OrgResumo[] }>('GET', '/api/orgs')
      const det = await Promise.all(lista.organizacoes.map((o) => api<{ escalas: DemoOrg['escalas'] }>('GET', `/api/orgs/${o.id}`).then((r) => ({ id: o.id, nome: o.nome, escalas: r.escalas }))))
      setOrgs(det)
      setMensagens((await api<{ mensagens: RegistroSaida[] }>('GET', '/api/demo/mensagens')).mensagens)
    } catch (e) {
      setErro(e instanceof Error ? e.message : String(e))
    }
  }, [])
  useEffect(() => { void carregar() }, [carregar])

  const reiniciar = async () => {
    setOcupado(true)
    try {
      await api('POST', '/api/demo/reiniciar')
      await carregar()
    } catch (e) {
      setErro(e instanceof Error ? e.message : String(e))
    } finally {
      setOcupado(false)
    }
  }

  return (
    <div className="min-h-screen bg-slate-50">
      <Topo />
      <main className="mx-auto max-w-6xl space-y-5 px-4 py-8">
        <div className="flex flex-wrap items-end justify-between gap-3">
          <div>
            <h1 className="text-2xl font-extrabold text-slate-900">Demonstração funcional</h1>
            <p className="mt-1 max-w-2xl text-sm text-slate-600">
              Você entrou como administrador das organizações de exemplo. Pode cadastrar, gerar, publicar e editar mensagens à vontade:
              telefones são fictícios e <strong>nenhuma mensagem sai</strong> — todas aparecem abaixo como simuladas.
            </p>
          </div>
          <Botao tom="secundario" title="Volta todos os dados de exemplo ao estado inicial" onClick={reiniciar} disabled={ocupado}>
            {ocupado ? <Loader2 className="h-4 w-4 animate-spin" /> : <RefreshCw className="h-4 w-4" />} Reiniciar dados
          </Botao>
        </div>
        <Erro texto={erro} />
        {!orgs && !erro && <p className="flex items-center gap-2 text-sm text-slate-500"><Loader2 className="h-4 w-4 animate-spin" /> Preparando a demonstração…</p>}
        <div className="grid gap-4 md:grid-cols-3">
          {orgs?.map((o) => (
            <Cartao key={o.id} titulo={o.nome} subtitulo={`${o.escalas.length} escala(s)`}>
              <ul className="space-y-3">
                {o.escalas.map((e) => (
                  <li key={e.id} className="rounded-xl border border-slate-200 p-3">
                    <div className="font-semibold text-slate-900">{e.nome}</div>
                    <div className="text-xs text-slate-500">{e.turnos} turnos publicados</div>
                    <div className="mt-2 flex flex-wrap gap-2 text-xs">
                      <a className="rounded-lg bg-slate-900 px-2.5 py-1 font-semibold text-white hover:bg-slate-700" title="O que a equipe vê pelo link" href={`#/e/${o.id}/${e.id}`}>Link da escala</a>
                      <a className="rounded-lg border border-slate-300 px-2.5 py-1 font-semibold text-slate-700 hover:bg-slate-50" title="Gerar, publicar, mensagens, agenda e imagem" href={`#${rotaPainel(`${o.id}/${e.id}`, '#/demo')}`}>Administrar</a>
                    </div>
                  </li>
                ))}
              </ul>
              <a href={`#${rotaPainel(o.id, '#/demo')}`} title="Identidade, administradores, cadastro e escalas" className="mt-3 inline-block text-sm font-semibold text-indigo-700 hover:underline">Organização e cadastro →</a>
            </Cartao>
          ))}
        </div>
        <Cartao titulo="Mensagens simuladas" subtitulo="Tudo o que a demonstração teria enviado, mais recente primeiro" acao={
          <Botao tom="secundario" title="Atualiza a lista" onClick={carregar}><RefreshCw className="h-4 w-4" /> Atualizar</Botao>}>
          {mensagens.length === 0 ? (
            <p className="text-sm text-slate-500">Nenhuma ainda. Abra uma escala → <em>Agenda e envios</em> → <em>Simular agendador</em>, ou publique uma alteração.</p>
          ) : (
            <ul className="max-h-[32rem] space-y-3 overflow-auto">
              {mensagens.map((m, i) => (
                <li key={i} className="rounded-xl bg-slate-50 p-3 text-sm">
                  <div className="mb-1 flex flex-wrap gap-2 text-xs text-slate-500">
                    <span className="font-semibold text-slate-700">{m.tipo}</span><span>→ {m.destino}</span><span>{quandoBR(m.em)}</span>
                    <span className="rounded bg-amber-100 px-1.5 text-amber-800">{ROTULO_ESTADO[m.estado]}</span>{m.imagem && <span>🖼️ com imagem</span>}
                  </div>
                  <pre className="whitespace-pre-wrap font-sans text-slate-800">{m.texto}</pre>
                </li>
              ))}
            </ul>
          )}
        </Cartao>
      </main>
    </div>
  )
}

// ───────────────────────────── entrar ─────────────────────────────
export const Entrar: React.FC<{ aoEntrar: () => void }> = ({ aoEntrar }) => {
  const [telefone, setTelefone] = useState('')
  const [codigo, setCodigo] = useState('')
  const [etapa, setEtapa] = useState<'numero' | 'codigo'>('numero')
  const [aviso, setAviso] = useState<string | null>(null)
  const [erro, setErro] = useState<string | null>(null)
  const [ocupado, setOcupado] = useState(false)

  const pedir = async () => {
    setOcupado(true); setErro(null)
    try {
      const r = await api<{ mensagem: string }>('POST', '/api/auth/codigo', { telefone })
      setAviso(r.mensagem); setEtapa('codigo')
    } catch (e) { setErro(e instanceof Error ? e.message : String(e)) } finally { setOcupado(false) }
  }
  const confirmar = async () => {
    setOcupado(true); setErro(null)
    try { await api('POST', '/api/auth/entrar', { telefone, codigo }); aoEntrar() } catch (e) { setErro(e instanceof Error ? e.message : String(e)) } finally { setOcupado(false) }
  }

  return (
    <div className="mx-auto mt-16 max-w-sm px-4">
      <Cartao titulo="Entrar no painel" subtitulo="Qualquer número de WhatsApp pode entrar: o código chega no próprio número e, na primeira vez, você cria a sua organização.">
        <div className="space-y-3">
          <label className="block text-sm font-medium text-slate-700">Número do WhatsApp (com DDD)
            <input inputMode="tel" autoComplete="tel" value={telefone} onChange={(e) => setTelefone(e.target.value)} disabled={etapa === 'codigo'}
              placeholder="(11) 90000-0000" title="Número do WhatsApp, com DDD" className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2.5 text-base" />
          </label>
          {etapa === 'codigo' && (
            <label className="block text-sm font-medium text-slate-700">Código de 6 dígitos
              <input inputMode="numeric" autoComplete="one-time-code" maxLength={6} value={codigo} onChange={(e) => setCodigo(e.target.value.replace(/\D/g, ''))}
                title="Código que chegou no WhatsApp" className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2.5 text-center text-2xl tracking-[.4em]" />
            </label>
          )}
          {aviso && <p className="text-sm text-slate-600">{aviso}</p>}
          <Erro texto={erro} />
          {etapa === 'numero'
            ? <Botao className="w-full" title="Envia o código para o WhatsApp" onClick={pedir} disabled={ocupado || telefone.replace(/\D/g, '').length < 10}>{ocupado && <Loader2 className="h-4 w-4 animate-spin" />} Receber código</Botao>
            : <div className="flex gap-2">
                <Botao tom="secundario" title="Corrigir o número ou pedir outro código" onClick={() => { setEtapa('numero'); setCodigo('') }}>Voltar</Botao>
                <Botao className="flex-1" title="Confere o código e abre o painel" onClick={confirmar} disabled={ocupado || codigo.length !== 6}>{ocupado && <Loader2 className="h-4 w-4 animate-spin" />} Entrar</Botao>
              </div>}
          <p className="text-xs text-slate-500">A sessão vale 30 dias neste aparelho. Quer só conhecer? <a className="font-semibold text-indigo-700 hover:underline" href="#/demo">Abra a demonstração</a>.</p>
        </div>
      </Cartao>
    </div>
  )
}

// ───────────────────────────── lista de organizações ─────────────────────────────
const ListaOrgs: React.FC<{ sessao: Sessao }> = ({ sessao }) => {
  const [orgs, setOrgs] = useState<OrgResumo[] | null>(null)
  const [nome, setNome] = useState('')
  const [tipo, setTipo] = useState('igreja')
  const [erro, setErro] = useState<string | null>(null)
  const carregar = useCallback(() => api<{ organizacoes: OrgResumo[] }>('GET', '/api/orgs').then((r) => setOrgs(r.organizacoes)).catch((e) => setErro(e.message)), [])
  useEffect(() => { void carregar() }, [carregar])
  const criar = async () => {
    setErro(null)
    try {
      const r = await api<{ organizacao: { id: string } }>('POST', '/api/orgs', { nome, tipo })
      ir(rotaPainel(r.organizacao.id))
    } catch (e) { setErro(e instanceof Error ? e.message : String(e)) }
  }
  return (
    <main className="mx-auto max-w-4xl space-y-5 px-4 py-8">
      <h1 className="text-2xl font-extrabold text-slate-900">Suas organizações</h1>
      {sessao.demo && <p className="rounded-xl bg-amber-50 p-3 text-sm text-amber-900">Modo demonstração: o que você criar aqui é de exemplo e some ao reiniciar.</p>}
      <div className="grid gap-3 sm:grid-cols-2">
        {orgs?.map((o) => (
          <a key={o.id} href={`#${rotaPainel(o.id)}`} title="Abrir a organização" className="rounded-2xl border border-slate-200 bg-white p-4 transition hover:-translate-y-0.5 hover:shadow-md">
            <div className="font-bold text-slate-900">{o.nome}</div>
            <div className="text-sm text-slate-500">{o.escalas} escala(s) · {o.tipo}</div>
          </a>
        ))}
        {orgs?.length === 0 && <p className="text-sm text-slate-500">Nenhuma organização ainda. Crie a primeira ao lado.</p>}
      </div>
      <Cartao titulo="Nova organização" subtitulo="Você será o primeiro administrador. Depois é possível incluir outros.">
        <div className="flex flex-wrap gap-2">
          <input value={nome} onChange={(e) => setNome(e.target.value)} placeholder="Nome da organização" title="Nome que aparece no link e nas mensagens" className="min-w-[14rem] flex-1 rounded-xl border border-slate-300 px-3 py-2" />
          <select value={tipo} onChange={(e) => setTipo(e.target.value)} title="Tipo de organização" className="rounded-xl border border-slate-300 px-3 py-2">
            {['igreja', 'portaria', 'saude', 'empresa', 'eventos', 'outro'].map((t) => <option key={t}>{t}</option>)}
          </select>
          <Botao title="Cria a organização" onClick={criar} disabled={nome.trim().length < 2}><Plus className="h-4 w-4" /> Criar</Botao>
        </div>
        <div className="mt-3"><Erro texto={erro} /></div>
      </Cartao>
    </main>
  )
}

// ───────────────────────────── roteador do produto ─────────────────────────────
export const Produto: React.FC = () => {
  const [rota, setRota] = useState(rotaAtual())
  const [sessao, setSessao] = useState<Sessao | null>(null)
  const [versao, setVersao] = useState('…')
  const lerSessao = useCallback(() => api<Sessao>('GET', '/api/auth/sessao').then(setSessao).catch(() => setSessao({ ativa: false })), [])

  useEffect(() => {
    const ouvir = () => setRota(rotaAtual())
    window.addEventListener('hashchange', ouvir)
    api<{ sha: string }>('GET', '/api/versao').then((v) => setVersao(v.sha.slice(0, 12))).catch(() => setVersao('indisponível'))
    return () => window.removeEventListener('hashchange', ouvir)
  }, [])
  // A demonstração tem o seu próprio espaço de rotas (`#/demo/...`) e a sua própria sessão no
  // servidor; a sessão real (`#/admin/...`) não é tocada por ela (SOL-20261231-63).
  const demo = rota[0] === 'demo'
  const r = demo ? rota.slice(1) : rota
  const painel = r[0] === 'admin'
  useEffect(() => { setSessao(null) }, [demo]) // trocou de modo: a sessão de um não vale para o outro
  useEffect(() => { if (painel) void lerSessao() }, [rota, painel, lerSessao])

  const sair = async () => {
    if (demo) { ir('/demo'); return } // sair do painel de exemplo volta à demonstração; a sessão real segue intacta
    await api('POST', '/api/auth/sair').catch(() => null); setSessao({ ativa: false }); ir('/')
  }

  if (r[0] === 'e' && r[1] && r[2]) return <VistaPublica org={r[1]} escala={r[2]} previa={location.hash.includes('previa=1')} />
  if (demo && !painel) return <Demo />
  if (!painel) return <Inicio versao={versao} />

  if (!sessao) return <div className="p-8 text-sm text-slate-500"><Loader2 className="inline h-4 w-4 animate-spin" /> Carregando…</div>
  return (
    <div className="min-h-screen bg-slate-50">
      <Topo sessao={sessao} aoSair={sair} />
      {!sessao.ativa ? (demo ? <Demo /> : <Entrar aoEntrar={lerSessao} />)
        : r[2] ? <PainelEscala org={r[1]} escala={r[2]} aba={r[3]} />
        : r[1] ? <PainelOrg org={r[1]} />
        : <ListaOrgs sessao={sessao} />}
    </div>
  )
}

export function mensagemDeErro(e: unknown): string {
  if (e instanceof ErroApi && e.status === 401) return 'Sua sessão terminou. Entre de novo.'
  return e instanceof Error ? e.message : String(e)
}
