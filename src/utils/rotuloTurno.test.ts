import { describe, expect, it } from 'vitest'
import { etiquetaDoTurno } from './rotuloTurno'

// SOL-20261231-63 — medido ao vivo em 31/12/2026: "MANHÃ / DIA" e "NOITE / NOITE" no plantão de 12 h.
describe('etiquetaDoTurno', () => {
  it('nome de período substitui o período genérico (o caso da prova ao vivo)', () => {
    expect(etiquetaDoTurno('MANHÃ', 'Dia')).toEqual({ principal: 'DIA', detalhe: null })
    expect(etiquetaDoTurno('NOITE', 'Noite')).toEqual({ principal: 'NOITE', detalhe: null })
    expect(etiquetaDoTurno('MANHÃ', 'manha')).toEqual({ principal: 'MANHA', detalhe: null })
    expect(etiquetaDoTurno('NOITE', ' noturno ')).toEqual({ principal: 'NOTURNO', detalhe: null })
  })

  it('nome de evento mantém o período em cima e o evento embaixo (controle)', () => {
    expect(etiquetaDoTurno('MANHÃ', 'Culto de domingo')).toEqual({ principal: 'MANHÃ', detalhe: 'Culto de domingo' })
    expect(etiquetaDoTurno('SANTA_CEIA', 'SANTA CEIA', 'DIA SEM ESCALA')).toEqual({ principal: 'DIA SEM ESCALA', detalhe: 'SANTA CEIA' })
  })

  it('sem nome, só o período', () => {
    expect(etiquetaDoTurno('TARDE', undefined)).toEqual({ principal: 'TARDE', detalhe: null })
    expect(etiquetaDoTurno('TARDE', '  ')).toEqual({ principal: 'TARDE', detalhe: null })
  })
})
