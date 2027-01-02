/**
 * FATOS DO MOTOR — os números que `docs/produto/MOTOR_V3.md` cita, MEDIDOS da escala de referência.
 *
 * 🔴 POR QUE ESTE ARQUIVO EXISTE. Portado do escala-porteiros (#25, SOL-20261231-10) para o escala-geral
 * (SOL-20261231-61). Lá, o documento do motor dizia que duas sequências herdadas eram de uma pessoa, e
 * eram de outra — achado do quarto crítico independente. O motor e a aba Conferir estavam certos; quem
 * errou foi texto digitado à mão. Número e nome digitados apodrecem; o remédio é medir e cobrar.
 *
 * Aqui, com os dados de demonstração do escala-geral (`docs/dados/`): (1) gera o ano de referência pelo
 * caminho do botão «Gerar escala» (24 versões, semente 1, juiz = aba Conferir); (2) mede os fatos da
 * auditoria estatística — máximo de semanas seguidas no mesmo dia (quartas incluídas), repetições de
 * companhia, equilíbrio de carga e passado preservado; (3) escreve o bloco entre os marcadores
 * `AUTO-INICIO`/`AUTO-FIM`; (4) confere o documento: bloco desatualizado ou tabela copiada à mão fora do
 * bloco REPROVA (`fatos-do-motor.test.ts`, que roda no CI).
 *
 * Diferença para o porteiros, declarada: não há colunas CP-SAT nem «versão 2» — aquelas eram referências
 * externas da escala real dos porteiros, que não existem para a demonstração genérica.
 *
 * Puro: recebe os dados já lidos (sem `fs`), para servir ao teste e a qualquer script.
 */
import { companhiaPublicadaAntes, conferirPassadoPreservado, cotaMensalJaPublicada, cotaMensalPublicadaDepois, historicoPublicadoAntes, montarBlocosParaPublicar, proximaEscalaPublicada } from './blocos'
import { diaDaSemana, diferencaEmDias, NOMES_DIA_CURTO, type DataISO } from './datas'
import { sequenciasNoDia } from './estatisticas'
import { gerarVariasVersoes, VERSOES_PADRAO } from './gerador'
import { construirGrade } from './malha'
import { medirAno } from './metricas-anuais'
import type { Bloco, Configuracao, Pessoa, Turno } from './tipos'
import { validar } from './validacao'

export const INICIO_REFERENCIA = '2027-01-01'
export const FIM_REFERENCIA = '2027-12-31'
export const SEMENTE_REFERENCIA = 1

export const MARCADOR_INICIO = '<!-- AUTO-INICIO: fatos-do-motor (gerado por `npm run doc:motor`; não edite à mão) -->'
export const MARCADOR_FIM = '<!-- AUTO-FIM: fatos-do-motor -->'

export interface Sequencia { pessoa: string; nome: string; semanas: number; inicio: DataISO; fim: DataISO; diaSemana: number }

export interface FatosDoMotor {
  /** Linhas da tabela: [métrica, valor]. */
  linhas: [string, string][]
  herdadas: Sequencia[]
  criadas: Sequencia[]
  /** Maior sequência de semanas seguidas, por dia da semana que tem turno (0=dom … 6=sáb). */
  maiorPorDia: Record<number, Sequencia | null>
  /** Os turnos publicados fora do ano de referência sobrevivem, intocados, à publicação dele? */
  passadoPreservado: boolean
  duras: number
}

export interface DadosDoMotor {
  config: Configuracao
  pessoas: Pessoa[]
  publicados: Bloco[]
}

const br = (n: number, casas = 2) => n.toFixed(casas).replace('.', ',')
const dataBR = (d: DataISO) => `${d.slice(8, 10)}/${d.slice(5, 7)}/${d.slice(0, 4)}`

/** Monta as opções exatamente como o botão «Gerar escala» (Admin.tsx). */
function montar(d: DadosDoMotor) {
  const { config, pessoas, publicados } = d
  const fronteira: Record<string, string> = {}
  for (const b of publicados) for (const t of b.turnos) {
    if (diferencaEmDias(t.data, INICIO_REFERENCIA) <= 0) continue
    for (const id of t.pessoas) if (!fronteira[id] || t.data > fronteira[id]) fronteira[id] = t.data
  }
  const grade = construirGrade({ inicio: INICIO_REFERENCIA, fim: FIM_REFERENCIA, malha: config.malhaPadrao, capacidadePadrao: config.capacidadePadrao, eventosSemEscala: config.eventosSemEscala })
  const elenco = pessoas.filter((p) => p.ativo).map((p) => p.id)
  const historico = historicoPublicadoAntes(publicados, INICIO_REFERENCIA)
  const posterior = proximaEscalaPublicada(publicados, FIM_REFERENCIA)
  const op = {
    inicio: INICIO_REFERENCIA, fim: FIM_REFERENCIA, grade, pessoas, elenco, malha: config.malhaPadrao,
    ultimaEscalaAnterior: fronteira, historicoAnterior: historico, pisoMinimo: config.pisoMinimo,
    escalasPorMesAnterior: cotaMensalJaPublicada(publicados, INICIO_REFERENCIA),
    escalasPorMesPosterior: cotaMensalPublicadaDepois(publicados, FIM_REFERENCIA),
    proximaEscalaPosterior: posterior,
    companhiaAnterior: companhiaPublicadaAntes(publicados, INICIO_REFERENCIA),
  }
  const relatorio = (bloco: Bloco) => validar({
    bloco, pessoas, config, ultimaEscalaAnterior: fronteira, historicoAnterior: historico,
    escalasPorMesAnterior: cotaMensalJaPublicada(publicados, INICIO_REFERENCIA, FIM_REFERENCIA), proximaEscalaPosterior: posterior,
  })
  return { op, relatorio, elenco, historico }
}

/** Gera o ano de referência pelo caminho do botão e mede tudo o que o documento cita. ~2–3 s. */
export function medirFatosDoMotor(d: DadosDoMotor): FatosDoMotor {
  const { pessoas, publicados } = d
  const ctx = montar(d)
  const escolha = gerarVariasVersoes(ctx.op, VERSOES_PADRAO, 3, SEMENTE_REFERENCIA, undefined, { aprovar: (b) => ctx.relatorio(b).aprovada })
  if (!escolha.melhor.ok) throw new Error(`a escala de referência não fechou: ${escolha.melhor.motivo}`)
  const bloco = escolha.melhor.bloco
  const turnos: Turno[] = bloco.turnos

  const m = medirAno(turnos, pessoas, ctx.elenco, ctx.historico)
  const rel = ctx.relatorio(bloco)
  const avisos = (id: string) => rel.resultados.find((r) => r.id === id)?.violacoes.length ?? 0
  const duras = rel.resultados.filter((r) => /^D\d+$/.test(r.id)).reduce((s, r) => s + r.violacoes.length, 0)
  const comGente = turnos.filter((t) => !t.santaCeia && t.pessoas.length > 0)
  const ativas = pessoas.filter((p) => p.ativo && ctx.elenco.includes(p.id))
  const semTeto = ativas.filter((p) => p.restricoes.tetoMensal == null).map((p) => m.carga[p.id] ?? 0)
  const soma = semTeto.reduce((s, x) => s + x, 0)
  const jain = (soma * soma) / (semTeto.length * semTeto.reduce((s, x) => s + x * x, 0))

  const formacoes = new Map<string, number>()
  for (const t of comGente) if (t.pessoas.length >= 2) {
    const k = [...t.pessoas].sort().join('|')
    formacoes.set(k, (formacoes.get(k) ?? 0) + 1)
  }
  const formacoes3 = [...formacoes.values()].filter((v) => v >= 3).length

  // As sequências no mesmo dia da semana, uma a uma, com nome — a mesma conta de `medirAno` (quem só
  // pode um dia da semana fica fora: para essa pessoa, repetir o dia não é escolha do motor).
  const herdadas: Sequencia[] = []
  const criadas: Sequencia[] = []
  const diasComTurno = [...new Set(comGente.map((t) => diaDaSemana(t.data)))].sort()
  const maiorPorDia: Record<number, Sequencia | null> = Object.fromEntries(diasComTurno.map((dia) => [dia, null]))
  for (const p of ativas) {
    if (p.restricoes.diasPermitidos && p.restricoes.diasPermitidos.length <= 1) continue
    const datas = [...(ctx.historico[p.id] ?? []).filter((x) => x < INICIO_REFERENCIA), ...comGente.filter((t) => t.pessoas.includes(p.id)).map((t) => t.data)]
    for (const s of sequenciasNoDia(datas, INICIO_REFERENCIA)) {
      const seq: Sequencia = { pessoa: p.id, nome: p.nome, semanas: s.semanas, inicio: s.inicio, fim: s.fim, diaSemana: s.diaSemana }
      const atual = maiorPorDia[s.diaSemana]
      if (s.diaSemana in maiorPorDia && (!atual || s.semanas > atual.semanas)) maiorPorDia[s.diaSemana] = seq
      if (s.semanas >= 4) (s.inicio < INICIO_REFERENCIA ? herdadas : criadas).push(seq)
    }
  }

  // Passado preservado: publicar o ano de referência não pode tirar nem mudar turno publicado fora dele.
  const montados = montarBlocosParaPublicar(publicados, bloco)
  const preservado = conferirPassadoPreservado(publicados, montados, bloco)
  const chaveFora = (bs: Bloco[]) => bs.flatMap((b) => b.turnos)
    .filter((t) => t.data < INICIO_REFERENCIA || t.data > FIM_REFERENCIA)
    .map((t) => `${t.data}|${t.tipo}|${[...t.pessoas].sort().join(',')}`).sort().join('\n')
  const passadoPreservado = preservado.ok && chaveFora(publicados) === chaveFora(montados)

  const maiorPorDiaTexto = Object.entries(maiorPorDia)
    .map(([dia, s]) => `${NOMES_DIA_CURTO[Number(dia)]} ${s ? s.semanas : 0}`).join(' · ')

  const linhas: [string, string][] = [
    ['Violações de regra dura', String(duras)],
    ['Piso de dias entre turnos (com o publicado antes)', String(m.piso)],
    ['Carga anual de quem não tem teto (mín–máx · índice de Jain)', `${Math.min(...semTeto)}–${Math.max(...semTeto)} · ${br(jain, 4)}`],
    ['Meses com diferença de carga de 2 ou mais', String(m.mesesComDiferenca2)],
    ['Máximo de semanas seguidas no mesmo dia, por dia da semana', maiorPorDiaTexto],
    ['Sequências de 4+ semanas no mesmo dia **criadas no ano**', String(m.sequencias4maisCriadas)],
    ['Sequências de 4+ semanas herdadas do publicado', String(m.sequencias4maisHerdadas)],
    ['Sequências de exatamente 3 semanas', String(m.sequencias3)],
    ['Avisos Q3 / Q4', `${avisos('Q3')} / ${avisos('Q4')}`],
    ['Par mais repetido (vezes juntos)', String(m.maiorPar)],
    ['Pares juntos 5 vezes ou mais', String(m.pares5mais)],
    ['Dupla exata / trio exato mais repetidos', `${m.maiorDupla} / ${m.maiorTrio}`],
    ['Formações exatas repetidas 3 vezes ou mais', String(formacoes3)],
    ['Intervalos de exatamente 7 dias', String(m.intervalos7)],
    ['Média de dias entre turnos', br(m.mediaIntervalo)],
    ['Maior intervalo de quem não tem teto', String(m.maiorIntervaloSemTeto)],
    ['Passado preservado (turnos publicados fora do ano intocados)', passadoPreservado ? `sim (${preservado.antes} turnos)` : `**NÃO** (${preservado.perdidos.length} dias perdidos)`],
  ]
  return { linhas, herdadas, criadas, maiorPorDia, passadoPreservado, duras }
}

const listaDeSequencias = (ss: Sequencia[]) =>
  ss.length ? ss.map((s) => `${s.nome} (${s.semanas} ${NOMES_DIA_CURTO[s.diaSemana]} seguidos, ${dataBR(s.inicio)} a ${dataBR(s.fim)})`).join('; ') : 'nenhuma'

/** O bloco de markdown que vai entre os marcadores. Determinístico: mesma entrada, mesmo texto. */
export function renderizarBlocoDoMotor(f: FatosDoMotor): string {
  return [
    MARCADOR_INICIO,
    '',
    `**Resultado — ${dataBR(INICIO_REFERENCIA)} a ${dataBR(FIM_REFERENCIA)}, dados de demonstração (\`docs/dados/\`), pelo botão «Gerar escala» (${VERSOES_PADRAO} versões, semente ${SEMENTE_REFERENCIA}, juiz = aba Conferir).**`,
    'Este bloco é GERADO pela escala de referência; o teste `fatos-do-motor.test.ts` reprova no CI se ele',
    'ficar diferente do que o motor produz.',
    '',
    `- **Sequências de 4+ semanas herdadas do publicado:** ${listaDeSequencias(f.herdadas)}.`,
    `- **Sequências de 4+ semanas criadas no ano:** ${listaDeSequencias(f.criadas)}.`,
    '',
    '| Métrica | **Motor versão 3** |',
    '|---|---|',
    ...f.linhas.map(([nome, valor]) => `| ${nome} | **${valor}** |`),
    '',
    MARCADOR_FIM,
  ].join('\n')
}

/** Troca o bloco entre os marcadores pelo novo. Sem marcadores: erro (não cria às cegas). */
export function substituirBloco(doc: string, bloco: string): string {
  const i = doc.indexOf(MARCADOR_INICIO)
  const j = doc.indexOf(MARCADOR_FIM)
  if (i < 0 || j < 0 || j < i) throw new Error('marcadores AUTO-INICIO/AUTO-FIM ausentes ou fora de ordem no MOTOR_V3.md')
  return doc.slice(0, i) + bloco + doc.slice(j + MARCADOR_FIM.length)
}

/**
 * O PORTÃO. Devolve a lista de problemas (vazia = aprovado):
 * 1. os marcadores existem, uma vez cada, e o bloco é exatamente o gerado;
 * 2. fora do bloco, nenhuma linha que fala de sequência herdada cita o nome de quem está ativo — o nome
 *    das herdadas só pode vir do bloco gerado (foi assim que o nome errado entrou no porteiros);
 * 3. fora do bloco, nenhuma tabela com a coluna «Motor versão 3» (a tabela de números é a do bloco).
 */
export function conferirDocDoMotor(doc: string, f: FatosDoMotor, pessoas: Pessoa[]): string[] {
  const problemas: string[] = []
  const conta = (s: string) => doc.split(s).length - 1
  if (conta(MARCADOR_INICIO) !== 1 || conta(MARCADOR_FIM) !== 1) {
    problemas.push('os marcadores AUTO-INICIO/AUTO-FIM devem aparecer exatamente uma vez cada')
    return problemas
  }
  const i = doc.indexOf(MARCADOR_INICIO)
  const j = doc.indexOf(MARCADOR_FIM) + MARCADOR_FIM.length
  const atual = doc.slice(i, j).replace(/\r\n/g, '\n')
  const esperado = renderizarBlocoDoMotor(f)
  if (atual !== esperado) {
    const a = atual.split('\n')
    const e = esperado.split('\n')
    const k = e.findIndex((l, n) => a[n] !== l)
    problemas.push(`bloco AUTO desatualizado (rode \`npm run doc:motor\`). 1ª diferença na linha ${k + 1} do bloco:\n  no doc:   ${a[k] ?? '(fim)'}\n  esperado: ${e[k] ?? '(fim)'}`)
  }

  const fora = (doc.slice(0, i) + '\n' + doc.slice(j)).split(/\r?\n/)
  const nomes = pessoas.filter((p) => p.ativo && !(p.restricoes.diasPermitidos && p.restricoes.diasPermitidos.length <= 1)).map((p) => p.nome)
  const contexto = /herdad|seguid|\bQ3\b/i
  for (const linha of fora) {
    if (!contexto.test(linha)) continue
    const citados = nomes.filter((n) => new RegExp(`(^|[^\\p{L}])${n.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}(?![\\p{L}])`, 'u').test(linha))
    if (citados.length) problemas.push(`texto livre cita ${citados.join(', ')} junto de herdadas/seguidas/Q3 fora do bloco gerado: «${linha.trim().slice(0, 140)}»`)
  }
  for (const linha of fora) {
    if (/^\|\s*Métrica\s*\|.*Motor versão 3/.test(linha)) problemas.push(`tabela com a coluna «Motor versão 3» fora do bloco gerado: «${linha.trim().slice(0, 140)}»`)
  }
  return problemas
}
