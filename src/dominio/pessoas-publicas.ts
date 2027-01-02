import type { Pessoa } from './tipos'

// Portado de escala-porteiros (SOL-20261231-61). Lá este arquivo também tem a lista branca do
// `pessoas.json` publicado; aqui só veio a parte que o motor versão 3 usa.

/**
 * 🔴 A REGRA ANTERIOR VAI JUNTO, SOZINHA — SOL-20261230-50 (achado C3 do crítico independente).
 *
 * Restrição nova vale para as próximas gerações; a escala publicada antes dela é conferida com a de
 * antes (`pessoasDaGeracao`). Em 30/12/2026 a regra antiga do Elson foi registrada à mão em
 * `restricoes.anteriores`. Sem isto, a próxima mudança de restrição feita pela TELA reprovaria na aba
 * Validação do site a parte da escala que já estava publicada. Quem tem a restrição mudada em relação
 * ao publicado ganha `{ ate: hoje, restricoes: as publicadas }` no fim da lista; o resto não muda.
 */
export function comRestricoesAnteriores(publicadas: readonly Pessoa[], novas: readonly Pessoa[], hoje: string): Pessoa[] {
  const vigentes = (r: Pessoa['restricoes'] | undefined) => {
    const { anteriores: _historico, ...resto } = r ?? {}
    return resto
  }
  const antes = new Map((publicadas || []).map((p) => [p.id, p]))
  return (novas || []).map((p) => {
    const publicada = antes.get(p.id)
    if (!publicada) return p
    const velha = vigentes(publicada.restricoes)
    if (JSON.stringify(velha) === JSON.stringify(vigentes(p.restricoes))) return p
    const historico = [...(p.restricoes.anteriores ?? publicada.restricoes.anteriores ?? [])]
    // Segunda mudança no mesmo dia: vale a regra de ANTES da primeira, que já está registrada.
    const registro = historico.some((r) => r.ate === hoje) ? historico : [...historico, { ate: hoje, restricoes: velha }]
    return { ...p, restricoes: { ...vigentes(p.restricoes), anteriores: registro } }
  })
}
