/**
 * Regrava o bloco AUTO-INICIO/AUTO-FIM de `docs/produto/MOTOR_V3.md` com os fatos medidos da escala de
 * referência (portado de escala-porteiros #25 na SOL-20261231-61). Roda o próprio teste-portão com
 * ATUALIZAR_DOC_MOTOR=1, para que gerar e conferir usem o MESMO código (`src/dominio/fatos-do-motor.ts`)
 * — sem cópia paralela.
 *
 * Uso: npm run doc:motor   (depois de mudar o motor ou os dados de demonstração)
 */
import { spawnSync } from 'node:child_process'

const r = spawnSync('npx', ['vitest', 'run', 'src/dominio/fatos-do-motor.test.ts'], {
  stdio: 'inherit',
  shell: process.platform === 'win32',
  env: { ...process.env, ATUALIZAR_DOC_MOTOR: '1' },
})
process.exit(r.status ?? 1)
