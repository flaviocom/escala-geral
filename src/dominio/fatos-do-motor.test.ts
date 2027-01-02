/**
 * 🔴 PORTÃO — a documentação do motor não pode divergir dos números gerados (SOL-20261231-61; portado de
 * escala-porteiros #25, onde o quarto crítico achou um nome errado num texto escrito à mão).
 *
 * Gera o ano de referência pelo caminho do botão (semente 1) e confere `docs/produto/MOTOR_V3.md`:
 * o bloco entre AUTO-INICIO/AUTO-FIM tem de ser exatamente o gerado, e o texto livre fora dele não pode
 * citar nomes junto de "herdada / seguidas / Q3".
 *
 * Atualizar o bloco depois de mudar o motor ou os dados: `npm run doc:motor` (ATUALIZAR_DOC_MOTOR=1).
 */
import { readFileSync, writeFileSync } from 'node:fs'
import { describe, expect, it } from 'vitest'
import { conferirDocDoMotor, medirFatosDoMotor, renderizarBlocoDoMotor, substituirBloco } from './fatos-do-motor'
import type { Bloco, Configuracao, Pessoa } from './tipos'

const ler = <T,>(nome: string): T => JSON.parse(readFileSync(new URL(`../../docs/dados/${nome}`, import.meta.url), 'utf8')) as T
const config = ler<Configuracao>('config.json')
const pessoas = ler<{ pessoas: Pessoa[] }>('pessoas.json').pessoas
const publicados = ler<{ blocos: Bloco[] }>('blocos.json').blocos
const DOC = new URL('../../docs/produto/MOTOR_V3.md', import.meta.url)

describe('🔴 MOTOR_V3.md bate com a escala de referência (SOL-20261231-61)', () => {
  const fatos = medirFatosDoMotor({ config, pessoas, publicados })
  if (process.env.ATUALIZAR_DOC_MOTOR === '1') {
    writeFileSync(DOC, substituirBloco(readFileSync(DOC, 'utf8'), renderizarBlocoDoMotor(fatos)))
  }
  const doc = readFileSync(DOC, 'utf8').replace(/\r\n/g, '\n') // checkout com CRLF no Windows
  const bloco = renderizarBlocoDoMotor(fatos)

  it('CONTROLE: o documento atual passa (bloco igual ao gerado, nenhum nome solto fora dele)', () => {
    expect(conferirDocDoMotor(doc, fatos, pessoas)).toEqual([])
  })

  it('a escala de referência é limpa: zero regra dura violada, nenhuma sequência de 4+ criada, passado preservado', () => {
    expect(fatos.duras).toBe(0)
    expect(fatos.criadas).toEqual([])
    expect(fatos.passadoPreservado).toBe(true)
    // Quarta é dia com turno na demonstração: o máximo de quartas seguidas é medido e fica abaixo de 4.
    expect(fatos.maiorPorDia[3]).not.toBeUndefined()
    expect(fatos.maiorPorDia[3]?.semanas ?? 0).toBeLessThan(4)
  })

  it('INFRATOR 1: texto livre com nome de pessoa junto de "herdada" fora do bloco REPROVA', () => {
    const nome = pessoas.find((p) => p.ativo && !(p.restricoes.diasPermitidos && p.restricoes.diasPermitidos.length <= 1))!.nome
    const p = conferirDocDoMotor(doc + `\n- A sequência herdada é de ${nome}.\n`, fatos, pessoas)
    expect(p).toHaveLength(1)
    expect(p[0]).toContain(nome)
  })

  it('INFRATOR 2: um número da tabela trocado à mão REPROVA (bloco desatualizado)', () => {
    expect((bloco.match(/\| Par mais repetido \(vezes juntos\) \|/g) || []).length).toBe(1) // âncora única
    expect(doc.split(bloco).length - 1).toBe(1)
    const errado = doc.replace(bloco, bloco.replace(/\| Par mais repetido \(vezes juntos\) \| \*\*(\d+)\*\* \|/, (_l, n) => `| Par mais repetido (vezes juntos) | **${Number(n) + 1}** |`))
    expect(errado).not.toBe(doc)
    expect(conferirDocDoMotor(errado, fatos, pessoas).join('\n')).toMatch(/bloco AUTO desatualizado/)
  })

  it('INFRATOR 3: tabela copiada à mão fora do bloco REPROVA; sem marcadores REPROVA', () => {
    expect(conferirDocDoMotor(doc + '\n| Métrica | **Motor versão 3** |\n', fatos, pessoas).join('\n')).toMatch(/Motor versão 3/)
    expect(conferirDocDoMotor(doc.replace(/<!-- AUTO-FIM[^>]*-->/, ''), fatos, pessoas).join('\n')).toMatch(/marcadores/)
  })

  it('CONTROLE 2: nome de pessoa fora do bloco em outro assunto passa', () => {
    const nome = pessoas.find((p) => p.ativo)!.nome
    expect(conferirDocDoMotor(doc + `\n- ${nome} entrou no elenco em agosto.\n`, fatos, pessoas)).toEqual([])
  })
})
