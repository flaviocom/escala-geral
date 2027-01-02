/**
 * Exceções por data na tela da malha (SOL-20261231-61) — a lógica pura de `editor-malha.ts` e o que o
 * escala-geral tem a mais que o porteiros: a HORA REAL viaja junto quando uma ocorrência é movida, e um
 * evento sem escala continua valendo sobre a data que recebeu a ocorrência.
 */
import { describe, expect, it } from 'vitest'
import { adicionarExcecao, atualizarExcecao, problemasDaMalha, removerExcecao } from './editor-malha'
import { construirGrade } from '../dominio/malha'
import type { Malha } from '../dominio/tipos'

const MALHA: Malha = {
  regras: [
    { diaSemana: 0, turnos: ['MANHA', 'NOITE'], horaInicio: '09:00', horaFim: '11:00' },
    { diaSemana: 6, turnos: ['TARDE'], somenteOcorrencia: 1, rotulo: 'ENSAIO', capacidade: 2, horaInicio: '15:00', horaFim: '17:00' },
  ],
}

describe('exceções por data', () => {
  it('adicionar, atualizar e remover mexem só na lista de exceções', () => {
    let m = adicionarExcecao(MALHA, 'mover', '2027-01-02', 3)
    m = atualizarExcecao(m, 0, 3, { para: '2027-01-16', rotulo: 'ensaio', motivo: 'mudou' })
    expect(m.excecoes).toEqual([{ tipo: 'mover', data: '2027-01-02', para: '2027-01-16', rotulo: 'ENSAIO', motivo: 'mudou' }])
    expect(removerExcecao(m, 0, 3).excecoes).toEqual([])
  })

  it('mover leva o turno com horário e quantidade; a data de origem fica sem ele', () => {
    const malha: Malha = { ...MALHA, excecoes: [{ tipo: 'mover', data: '2027-01-02', para: '2027-01-16', rotulo: 'ENSAIO' }] }
    const grade = construirGrade({ inicio: '2027-01-01', fim: '2027-01-31', malha, capacidadePadrao: 3 })
    expect(grade.filter((t) => t.rotulo === 'ENSAIO').map((t) => [t.data, t.capacidade, t.horaInicio, t.horaFim]))
      .toEqual([['2027-01-16', 2, '15:00', '17:00']])
  })

  it('cancelar tira só o turno indicado; dia extra entra com a quantidade escolhida', () => {
    const malha: Malha = {
      ...MALHA,
      excecoes: [
        { tipo: 'cancelar', data: '2027-01-03', turno: 'NOITE' },
        { tipo: 'extra', data: '2027-01-06', turno: 'NOITE', capacidade: 5, rotulo: 'BATISMO' },
      ],
    }
    const grade = construirGrade({ inicio: '2027-01-01', fim: '2027-01-10', malha, capacidadePadrao: 3 })
    expect(grade.filter((t) => t.data === '2027-01-03').map((t) => t.tipo)).toEqual(['MANHA'])
    expect(grade.find((t) => t.data === '2027-01-06')).toMatchObject({ tipo: 'NOITE', capacidade: 5, rotulo: 'BATISMO' })
  })

  it('INFRATOR × CONTROLE: evento sem escala de dia todo vale também sobre a ocorrência movida para a data', () => {
    const malha: Malha = { ...MALHA, excecoes: [{ tipo: 'mover', data: '2027-01-02', para: '2027-01-16' }] }
    const comEvento = construirGrade({ inicio: '2027-01-01', fim: '2027-01-31', malha, capacidadePadrao: 3, eventosSemEscala: [{ nome: 'Reforma', data: '2027-01-16', diaTodo: true }] })
    expect(comEvento.filter((t) => t.data === '2027-01-16').map((t) => [t.capacidade, t.rotulo])).toEqual([[0, 'Reforma']])
    const semEvento = construirGrade({ inicio: '2027-01-01', fim: '2027-01-31', malha, capacidadePadrao: 3 })
    expect(semEvento.filter((t) => t.data === '2027-01-16').map((t) => t.capacidade)).toEqual([2])
  })

  it('problemas: data inexistente, mover para a mesma data e dia extra sem gente são apontados', () => {
    const malha: Malha = {
      ...MALHA,
      excecoes: [
        { tipo: 'cancelar', data: '2027-02-31' },
        { tipo: 'mover', data: '2027-01-02', para: '2027-01-02' },
        { tipo: 'extra', data: '2027-01-06', turno: 'NOITE', capacidade: 0 },
      ],
    }
    const p = problemasDaMalha(malha, 3).filter((x) => x.startsWith('Exceção'))
    expect(p).toEqual([
      'Exceção 1: a data não existe no calendário.',
      'Exceção 2: a nova data é igual à original.',
      'Exceção 3: informe pelo menos 1 pessoa.',
    ])
  })
})
