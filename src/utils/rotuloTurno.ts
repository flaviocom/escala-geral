/**
 * Etiqueta do turno na tela pública e na imagem do WhatsApp — UMA regra para as duas superfícies.
 *
 * 🔴 Achado na prova ao vivo de 31/12/2026 (SOL-20261231-63): o plantão de 12 horas do hospital de
 * demonstração aparecia como **"MANHÃ / DIA"** e **"NOITE / NOITE"**. O turno de dia cai no período
 * MANHÃ (o tipo interno) e tem o nome "Dia" na malha; o de noite tem o nome "Noite". A comparação
 * antiga (`rotulo !== type`) era sensível a maiúsculas e acentos e não sabia que "Dia" também é
 * nome de período — então imprimia os dois.
 *
 * Regra: se o nome dado na malha já É um nome de período (dia, noite, manhã, tarde, madrugada,
 * diurno, noturno, integral), ele substitui o período genérico — aparece só ele. Se for um nome de
 * evento ("Culto de domingo", "Reunião"), o período continua em cima e o nome embaixo, como antes.
 */
const NOMES_DE_PERIODO = new Set(['MANHA', 'TARDE', 'NOITE', 'DIA', 'MADRUGADA', 'DIURNO', 'NOTURNO', 'INTEGRAL'])

export function normalizarRotulo(texto: string): string {
  return texto.normalize('NFD').replace(/[̀-ͯ]/g, '').trim().toUpperCase()
}

/** `principal` é a linha de cima; `detalhe`, quando existe, é o nome do evento embaixo. */
export function etiquetaDoTurno(tipo: string, rotulo?: string | null, nomeDoTipo: string = tipo): { principal: string; detalhe: string | null } {
  const r = (rotulo ?? '').trim()
  if (!r) return { principal: nomeDoTipo, detalhe: null }
  const n = normalizarRotulo(r)
  if (n === normalizarRotulo(tipo) || n === normalizarRotulo(nomeDoTipo) || NOMES_DE_PERIODO.has(n)) {
    return { principal: r.toUpperCase(), detalhe: null }
  }
  return { principal: nomeDoTipo, detalhe: r }
}
