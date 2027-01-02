/**
 * SOL-20261230-50 · DEC-20261230-21 (escala-porteiros) — o motor otimizado: companhia com peso, mais
 * versões, busca local e a cascata de escolha. Portado na SOL-20261231-61 com o elenco SINTÉTICO: as
 * provas com os dados reais dos porteiros (o histórico deles de dezembro de 2026) ficam lá; aqui a prova
 * do ano inteiro com os dados de demonstração é o `fatos-do-motor.test.ts`.
 */
import { describe, expect, it } from 'vitest'
import { gerar, gerarVariasVersoes, PESO_COMPANHIA_PADRAO, type Sucesso } from './gerador'
import { compararQualidade, medirQualidade, otimizarTurnos, pisoComFronteiras } from './otimizador'
import { comRestricoesAnteriores } from './pessoas-publicas'
import { companhiaPublicadaAntes } from './blocos'
import { construirGrade, MALHA_ATUAL } from './malha'
import { diaDaSemana } from './datas'
import { validar } from './validacao'
import { pessoasDaGeracao, type Bloco, type Configuracao, type Pessoa, type Turno } from './tipos'

// ---------------------------------------------------------------------------
// O otimizador por dentro, com elenco sintético
// ---------------------------------------------------------------------------

const sinteticas = (n: number): Pessoa[] => Array.from({ length: n }, (_, i) => ({ id: `p${i + 1}`, nome: `P${i + 1}`, ativo: true, restricoes: {} }))
const CONFIG_SINT: Configuracao = {
  versao: 1, capacidadePadrao: 3, malhaPadrao: MALHA_ATUAL, eventosSemEscala: [],
  identidade: { titulo: 't', subtitulo: 's', logo: '', pessoa: { singular: 'Pessoa', plural: 'Pessoas' } },
}
const opSint = (n = 12) => {
  const ps = sinteticas(n)
  return {
    inicio: '2026-09-01', fim: '2026-11-30', pessoas: ps, elenco: ps.map((p) => p.id), malha: MALHA_ATUAL,
    grade: construirGrade({ inicio: '2026-09-01', fim: '2026-11-30', malha: MALHA_ATUAL, capacidadePadrao: 3, eventosSemEscala: [] }),
  }
}

describe('busca local — nunca piora e nunca quebra regra dura', () => {
  const o = opSint()
  const base = gerar({ ...o, pesoCompanhia: 0 })
  if (!base.ok) throw new Error(base.motivo)

  it('a qualidade depois é igual ou melhor, e a escala continua aprovada com o mesmo piso', () => {
    const r = otimizarTurnos(base.bloco.turnos, { ...o, piso: base.pisoAlcancado })
    expect(compararQualidade(r.depois, r.antes)).toBeLessThanOrEqual(0)
    const bloco = { ...base.bloco, turnos: r.turnos }
    expect(validar({ bloco, pessoas: o.pessoas, ultimaEscalaAnterior: {}, config: CONFIG_SINT }).aprovada).toBe(true)
    expect(pisoComFronteiras(r.turnos)!).toBeGreaterThanOrEqual(base.pisoAlcancado)
    expect(r.turnos.every((t, i) => t.pessoas.length === base.bloco.turnos[i].pessoas.length)).toBe(true)
  })

  it('determinística: mesma entrada, mesma saída, byte a byte', () => {
    const a = otimizarTurnos(base.bloco.turnos, { ...o, piso: base.pisoAlcancado })
    const b = otimizarTurnos(base.bloco.turnos, { ...o, piso: base.pisoAlcancado })
    expect(JSON.stringify(a.turnos)).toBe(JSON.stringify(b.turnos))
  })

  it('não altera a escala de entrada (trabalha numa cópia)', () => {
    const antes = JSON.stringify(base.bloco.turnos)
    otimizarTurnos(base.bloco.turnos, { ...o, piso: base.pisoAlcancado })
    expect(JSON.stringify(base.bloco.turnos)).toBe(antes)
  })

  it('respeita restrições: quem só pode no domingo à noite nunca é trocado para outro turno', () => {
    const ps = sinteticas(12).map((p, i) => (i === 0 ? { ...p, restricoes: { diasPermitidos: [0], turnosPermitidos: ['NOITE' as const], tetoMensal: 2 } } : p))
    const oo = { ...opSint(), pessoas: ps }
    const g = gerar(oo)
    if (!g.ok) throw new Error(g.motivo)
    const r = otimizarTurnos(g.bloco.turnos, { ...oo, piso: g.pisoAlcancado })
    const dele = r.turnos.filter((t) => t.pessoas.includes('p1'))
    expect(dele.every((t) => diaDaSemana(t.data) === 0 && t.tipo === 'NOITE')).toBe(true)
    expect(validar({ bloco: { ...g.bloco, turnos: r.turnos }, pessoas: ps, ultimaEscalaAnterior: {}, config: CONFIG_SINT }).aprovada).toBe(true)
  })

  it('a régua rápida conta os mesmos avisos de Q3 e Q4 que a validação oficial', () => {
    const rel = validar({ bloco: base.bloco, pessoas: o.pessoas, ultimaEscalaAnterior: {}, config: CONFIG_SINT })
    const q = Object.fromEntries(rel.resultados.map((r) => [r.id, r]))
    const m = medirQualidade(base.bloco.turnos, o)
    expect(m.avisosQ3).toBe(q.Q3.violacoes.length)
    expect(Math.min(10, m.avisosQ4)).toBe(q.Q4.violacoes.length)
  })
})

describe('peso de companhia na construção', () => {
  const contarMaiorPar = (turnos: Turno[]) => {
    const pares = new Map<string, number>()
    for (const t of turnos) {
      const ps = [...t.pessoas].sort()
      for (let i = 0; i < ps.length; i++) for (let j = i + 1; j < ps.length; j++) pares.set(`${ps[i]}|${ps[j]}`, (pares.get(`${ps[i]}|${ps[j]}`) ?? 0) + 1)
    }
    return Math.max(...pares.values())
  }

  it('INFRATOR × CONTROLE: com peso, o par mais repetido cai; com peso 0, é o gerador de antes', () => {
    const o = opSint(9)
    const sem = gerar({ ...o, pesoCompanhia: 0 })
    const com = gerar({ ...o, pesoCompanhia: PESO_COMPANHIA_PADRAO })
    if (!sem.ok || !com.ok) throw new Error('não gerou')
    expect(contarMaiorPar(com.bloco.turnos)).toBeLessThan(contarMaiorPar(sem.bloco.turnos))
    // Peso ausente = 0: os blocos antigos continuam refeitos byte a byte.
    const ausente = gerar(o)
    if (!ausente.ok) throw new Error('não gerou')
    expect(JSON.stringify(ausente.bloco.turnos)).toBe(JSON.stringify(sem.bloco.turnos))
    expect(sem.bloco.companhia).toBeUndefined()
  })

  it('o histórico de companhia lê só pares do MESMO turno, antes do início, dentro da janela', () => {
    const b: Bloco = {
      id: 'b', inicio: '2026-12-01', fim: '2026-12-31', geradoEm: '2026-12-01', origem: 'algoritmo', pisoAlcancado: 7,
      elenco: ['a', 'b', 'c'], malha: MALHA_ATUAL,
      turnos: [
        { data: '2026-12-27', tipo: 'MANHA', pessoas: ['b', 'a'], capacidade: 2 },
        { data: '2026-12-27', tipo: 'NOITE', pessoas: ['c'], capacidade: 1 },
        { data: '2026-12-20', tipo: 'NOITE', pessoas: ['a', 'b', 'c'], capacidade: 3 },
        { data: '2026-08-01', tipo: 'NOITE', pessoas: ['a', 'c'], capacidade: 2 },
      ],
    }
    expect(companhiaPublicadaAntes([b], '2027-01-01')).toEqual({ 'a|b': 2, 'a|c': 1, 'b|c': 1 })
  })
})

describe('a cascata de escolha (DEC-20261230-21)', () => {
  it('uma versão reprovada pelo juiz das regras duras perde para qualquer aprovada', () => {
    const o = opSint()
    const todas = gerarVariasVersoes(o, 6, 3, 1)
    if (!todas.melhor.ok) throw new Error('não gerou')
    const recusada = JSON.stringify(todas.melhor.bloco.turnos)
    const comJuiz = gerarVariasVersoes(o, 6, 3, 1, undefined, { aprovar: (b) => JSON.stringify(b.turnos) !== recusada })
    if (!comJuiz.melhor.ok) throw new Error('não gerou')
    expect(JSON.stringify(comJuiz.melhor.bloco.turnos)).not.toBe(recusada)
  })

  it('entre as de piso máximo, a escolhida é a melhor pela régua de qualidade', () => {
    const o = opSint()
    const r = gerarVariasVersoes(o, 12, 3, 5)
    if (!r.melhor.ok) throw new Error('não gerou')
    const topo = Math.max(...r.versoes.filter((v) => v.resultado.ok).map((v) => (v.resultado as Sucesso).pisoAlcancado))
    const doTopo = r.versoes.filter((v) => v.resultado.ok && (v.resultado as Sucesso).pisoAlcancado === topo)
    const melhorQ = medirQualidade(r.melhor.bloco.turnos, o)
    for (const v of doTopo) expect(compararQualidade(melhorQ, v.qualidade!)).toBeLessThanOrEqual(0)
  })
})

describe('a regra anterior vai junto quando a tela publica uma mudança de restrição (achado C3)', () => {
  const ana = (r: Pessoa['restricoes']): Pessoa => ({ id: 'ana', nome: 'Ana', ativo: true, restricoes: r })

  it('INFRATOR × CONTROLE: restrição mudada ganha a de antes com a data de hoje; a igual não muda', () => {
    const [mudou] = comRestricoesAnteriores([ana({ diasProibidos: [3] })], [ana({ diasPermitidos: [0] })], '2027-02-01')
    expect(mudou.restricoes).toEqual({ diasPermitidos: [0], anteriores: [{ ate: '2027-02-01', restricoes: { diasProibidos: [3] } }] })
    const [igual] = comRestricoesAnteriores([ana({ diasProibidos: [3] })], [ana({ diasProibidos: [3] })], '2027-02-01')
    expect(igual.restricoes).toEqual({ diasProibidos: [3] })
  })

  it('duas mudanças no mesmo dia guardam a regra de antes da primeira', () => {
    const primeira = comRestricoesAnteriores([ana({ tetoMensal: 3 })], [ana({ tetoMensal: 2 })], '2027-02-01')
    const [segunda] = comRestricoesAnteriores(primeira, [{ ...primeira[0], restricoes: { ...primeira[0].restricoes, tetoMensal: 1 } }], '2027-02-01')
    expect(segunda.restricoes.anteriores).toEqual([{ ate: '2027-02-01', restricoes: { tetoMensal: 3 } }])
  })

  it('o bloco gerado antes da mudança é conferido com a regra de antes; o de depois, com a de hoje', () => {
    const [p] = comRestricoesAnteriores([ana({ diasProibidos: [3] })], [ana({ diasPermitidos: [0] })], '2027-02-01')
    expect(pessoasDaGeracao([p], { geradoEm: '2027-01-15' })[0].restricoes).toEqual({ diasProibidos: [3] })
    expect(pessoasDaGeracao([p], { geradoEm: '2027-02-02' })[0].restricoes.diasPermitidos).toEqual([0])
  })
})
