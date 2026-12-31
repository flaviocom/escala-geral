/**
 * Destino de publicação no SERVIDOR do escala-geral (SOL-20261229-83).
 *
 * O painel nasceu publicando pela API do GitHub com um token guardado no navegador. No produto com
 * várias organizações, quem guarda e publica é o servidor, com a sessão do administrador — sem token.
 * Quando um destino está definido, o `Admin` usa este caminho; sem ele, segue o caminho antigo
 * (GitHub Pages), que continua valendo para quem clonou o modelo do repositório.
 */
export interface ResultadoServidor {
  ok: boolean
  erro?: string
  commits: { caminho: string }[]
  link?: string
  afetados?: number
  turnos?: number | null
}

export interface DestinoServidor {
  /** Nome curto da escala, para os textos da tela ("Plantão de enfermagem"). */
  rotulo: string
  publicar(arquivo: string, conteudo: unknown, mensagem: string, testar: boolean): Promise<ResultadoServidor>
}

let destino: DestinoServidor | null = null

export function definirDestinoServidor(d: DestinoServidor | null): void {
  destino = d
}

export function destinoServidor(): DestinoServidor | null {
  return destino
}
