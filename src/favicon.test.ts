import { describe, expect, it } from 'vitest'
import { existsSync, readFileSync } from 'node:fs'
import { resolve } from 'node:path'

// SOL-20261231-63 — medido ao vivo em 31/12/2026: GET /favicon.ico → 404 em escalas.charmway.com.br.
// O servidor já sabia servir /favicon.ico (`arquivo_do_site`); faltava o arquivo e o link no HTML.
describe('ícone da aba', () => {
  const raiz = resolve(__dirname, '..')
  it('os dois arquivos existem em public/ (vão para docs/ no build)', () => {
    expect(existsSync(resolve(raiz, 'public/favicon.ico'))).toBe(true)
    expect(existsSync(resolve(raiz, 'public/favicon.svg'))).toBe(true)
  })
  it('o index.html aponta para eles', () => {
    const html = readFileSync(resolve(raiz, 'index.html'), 'utf8')
    expect(html).toMatch(/rel="icon"[^>]*href="\/favicon\.svg"/)
    expect(html).toMatch(/href="\/favicon\.ico"/)
  })
})
