/**
 * Cliente da API do servidor do escala-geral (SOL-20261229-83). Mesma origem, cookie de sessão
 * HttpOnly — o navegador nunca vê o token.
 */
export class ErroApi extends Error {
  status: number
  constructor(status: number, mensagem: string) {
    super(mensagem)
    this.status = status
  }
}

export async function api<T>(metodo: 'GET' | 'POST' | 'PUT', caminho: string, corpo?: unknown): Promise<T> {
  let resp: Response
  try {
    resp = await fetch(caminho, {
      method: metodo,
      credentials: 'same-origin',
      headers: corpo === undefined ? undefined : { 'Content-Type': 'application/json' },
      body: corpo === undefined ? undefined : JSON.stringify(corpo),
    })
  } catch {
    throw new ErroApi(0, 'Sem conexão com o servidor. Confira a internet e tente de novo.')
  }
  const tipo = resp.headers.get('Content-Type') ?? ''
  const dados = tipo.includes('application/json') ? await resp.json() : null
  if (!resp.ok) throw new ErroApi(resp.status, (dados && dados.erro) || `Falha (HTTP ${resp.status})`)
  return dados as T
}

export interface Sessao { ativa: boolean; demo?: boolean; telefone?: string; expira?: string }
export interface OrgResumo { id: string; nome: string; tipo?: string; demo?: boolean; escalas: number }
export interface Identidade { titulo: string; subtitulo: string; logo: string; cor: string }
export interface Organizacao {
  id: string; nome: string; tipo: string; fuso: string; demo: boolean; identidade: Identidade
  admins: { telefone: string; nome: string }[]
}
export interface EscalaResumo { id: string; nome: string; modelo: string; versao: number; publicadaEm?: string; link: string; turnos: number }
export interface PessoaCadastro {
  id?: string; nome: string; nomeCompleto: string; comoChamar: string; telefone: string; ativo: boolean; escalas: string[]
  /** A própria pessoa pediu, pelo link do rodapé, para não receber mensagens (só leitura). */
  naoRecebe?: boolean
}
export interface Modelo { texto: string; objetivo: string; tamanho: 'curto' | 'medio' | 'longo'; padrao: string | null; versao: number; historico: { texto: string; versao: number }[] }
export interface Lembrete {
  id: string; nome: string; ativo: boolean; cobertura: 'semana' | 'turno' | 'alteracao' | 'mensal'
  dias: number[]; antecedencia: number; hora: string; modelo: Modelo
}
export interface Escala {
  id: string; nome: string; modelo: string; versao: number; publicadaEm?: string; lembretes: Lembrete[]
  horarios: Record<string, string>; grupo: string; mensal: { cancelados: string[] }
}
export interface Catalogo {
  escalas: { id: string; nome: string; descricao: string; pacote: string }[]
  variaveis: Record<string, string>
  mensagens: Record<string, { nome: string; texto: string }>
  fusos: string[]
}
export interface RegistroSaida {
  em: string; org: string; escala?: string; tipo: string; destino: string; texto: string; imagem: boolean
  estado: 'simulado' | 'bloqueado' | 'enviado' | 'falhou' | 'incerto'; motivo?: string
  /** Por que o destino podia receber: pessoa cadastrada, administrador, grupo da escala ou código ao próprio número. */
  autorizacao?: string
}

export const ROTULO_ESTADO: Record<RegistroSaida['estado'], string> = {
  simulado: 'Simulado (não saiu)',
  bloqueado: 'Não saiu (bloqueado)',
  enviado: 'Enviado',
  falhou: 'Falhou',
  incerto: 'Incerto',
}

/** Data e hora de São Paulo no formato brasileiro. */
export function quandoBR(iso?: string | null): string {
  if (!iso) return '—'
  const d = new Date(iso)
  if (Number.isNaN(d.getTime())) return iso
  return d.toLocaleString('pt-BR', { timeZone: 'America/Sao_Paulo', day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit' })
}
