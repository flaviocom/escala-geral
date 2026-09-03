/**
 * Compila módulos TypeScript do produto em memória para os portões que rodam no Node.
 *
 * Não usa arquivos dentro de `node_modules`: gestores como pnpm e instalações com junction podem
 * deixar essa pasta fora do repositório, o que tornaria `../src` uma rota inválida.
 */
import { createRequire } from 'node:module'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const RAIZ = join(dirname(fileURLToPath(import.meta.url)), '..', '..')

export async function compilarModulo({ exportacoes, nomeFonte = 'modulo-compartilhado.ts' }) {
  const require = createRequire(import.meta.url)
  const esbuild = require('esbuild')
  const resultado = esbuild.buildSync({
    stdin: {
      contents: exportacoes.join('\n'),
      resolveDir: RAIZ,
      sourcefile: nomeFonte,
      loader: 'ts',
    },
    format: 'esm',
    platform: 'node',
    bundle: true,
    write: false,
  })
  const codigo = resultado.outputFiles[0].text
  return import(`data:text/javascript;base64,${Buffer.from(codigo).toString('base64')}`)
}
