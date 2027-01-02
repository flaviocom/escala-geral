/**
 * EXCEÇÕES POR DATA, na mesma tela da malha — SOL-20261231-61 (portado de escala-porteiros,
 * SOL-20261230-35 / DEC-20261230-17).
 *
 * A recorrência (os eventos da malha acima) diz o que acontece toda semana ou todo mês. A exceção mexe
 * numa data só: cancelar, mover ou acrescentar um dia extra. A lógica mora em `editor-malha.ts` (pura e
 * testada); aqui só a apresentação. 🔴 Só as EXCEÇÕES saem daqui: as regras da malha voltam intocadas
 * (o editor do porteiros expande regra de vários turnos em uma por turno; o escala-geral não quer isso
 * numa tela que só mexe em exceção).
 */
import React from 'react'
import { CalendarPlus, CalendarX2, MoveRight, Trash2 } from 'lucide-react'
import { formatarBR, hojeSaoPaulo } from '../dominio/datas'
import { ROTULO_TURNO, type ExcecaoMalha, type Malha, type TipoTurno } from '../dominio/tipos'
import { adicionarExcecao, atualizarExcecao, problemasDaMalha, removerExcecao } from './editor-malha'

const TURNOS: TipoTurno[] = ['MANHA', 'TARDE', 'NOITE']
const campo = ['mt-1', 'block', 'w-full', 'min-h-10', 'rounded-lg', 'border', 'border-gray-300', 'bg-white', 'px-2', 'text-sm', 'normal-case', 'font-normal', 'tracking-normal', 'text-gray-900'].join(' ')
const rotuloCampo = ['block', 'text-[11px]', 'font-semibold', 'uppercase', 'tracking-wide', 'text-gray-500'].join(' ')
const botao = ['inline-flex', 'min-h-10', 'items-center', 'gap-1.5', 'rounded-lg', 'border', 'border-amber-300', 'bg-white', 'px-3', 'text-sm', 'font-semibold', 'text-amber-800', 'transition-colors', 'hover:bg-amber-50', 'active:scale-[0.98]'].join(' ')

const DESCRICAO: Record<ExcecaoMalha['tipo'], string> = {
  cancelar: 'Cancelar uma data',
  mover: 'Mover uma ocorrência',
  extra: 'Dia extra',
}

export const ExcecoesDaMalha: React.FC<{
  malha: Malha
  capacidadePadrao: number
  aoMudar: (m: Malha) => void
}> = ({ malha, capacidadePadrao, aoMudar }) => {
  const excecoes = malha.excecoes ?? []
  // Só as exceções mudam: a lista de regras volta exatamente como estava.
  const aplicar = (m: Malha) => aoMudar({ ...malha, excecoes: m.excecoes ?? [] })
  const problemas = problemasDaMalha({ regras: malha.regras, excecoes }, capacidadePadrao).filter((p) => p.startsWith('Exceção'))
  const hoje = hojeSaoPaulo()

  return (
    <section aria-labelledby="excecoes-titulo" className="mt-6 border-t border-gray-100 pt-5">
      <h4 id="excecoes-titulo" className="text-sm font-bold text-gray-800">Exceções por data</h4>
      <p className="mt-1 text-xs leading-relaxed text-gray-500">
        Mexem em uma data só; a repetição continua normal nas outras. <strong>Mover</strong> leva o turno para outra data
        com o mesmo tipo, horário e quantidade; <strong>Cancelar</strong> tira os turnos daquela data; <strong>Dia extra</strong> acrescenta
        um evento especial com a quantidade de pessoas que você quiser. Valem em toda geração que incluir a data.
      </p>
      <ul className="mt-3 space-y-2" aria-label="Exceções por data">
        {excecoes.length === 0 && <li className="rounded-lg bg-gray-50 px-3 py-2 text-xs text-gray-500">Nenhuma exceção cadastrada.</li>}
        {excecoes.map((e, i) => (
          <li key={i} className="rounded-lg border border-amber-200 bg-amber-50/60 p-2.5">
            <p className="mb-2 text-xs font-bold text-amber-900">{DESCRICAO[e.tipo]}</p>
            <div className="grid grid-cols-2 gap-2 sm:grid-cols-6">
              <label className={rotuloCampo}>{e.tipo === 'mover' ? 'Data original' : 'Data'}
                <input id={`excecao-data-${i}`} type="date" value={e.data} title="Data afetada" className={campo}
                  onChange={(ev) => aplicar(atualizarExcecao(malha, i, capacidadePadrao, { data: ev.target.value }))} />
              </label>
              {e.tipo === 'mover' && (
                <label className={rotuloCampo}>Nova data
                  <input id={`excecao-para-${i}`} type="date" value={e.para} title="Para qual data a ocorrência vai" className={campo}
                    onChange={(ev) => aplicar(atualizarExcecao(malha, i, capacidadePadrao, { para: ev.target.value }))} />
                </label>
              )}
              <label className={rotuloCampo}>Turno
                <select id={`excecao-turno-${i}`} value={e.turno ?? ''} title={e.tipo === 'extra' ? 'Turno do dia extra' : 'Deixe em "todos do dia" para valer para todos os turnos da data'} className={campo}
                  onChange={(ev) => aplicar(atualizarExcecao(malha, i, capacidadePadrao, { turno: ev.target.value as TipoTurno | '' }))}>
                  {e.tipo !== 'extra' && <option value="">todos do dia</option>}
                  {TURNOS.map((t) => <option key={t} value={t}>{ROTULO_TURNO[t]}</option>)}
                </select>
              </label>
              <label className={rotuloCampo}>Rótulo
                <input id={`excecao-rotulo-${i}`} value={e.rotulo ?? ''} placeholder={e.tipo === 'extra' ? 'ex.: EVENTO ESPECIAL' : 'opcional'}
                  title={e.tipo === 'extra' ? 'Nome do dia extra, que aparece na escala' : 'Para mexer só no turno que tem este rótulo; em branco vale para todos'} className={campo}
                  onChange={(ev) => aplicar(atualizarExcecao(malha, i, capacidadePadrao, { rotulo: ev.target.value }))} />
              </label>
              {e.tipo === 'extra' && (
                <label className={rotuloCampo}>Pessoas
                  <input id={`excecao-capacidade-${i}`} type="number" inputMode="numeric" min={1} max={50} value={e.capacidade}
                    title="Quantidade de pessoas no dia extra" className={campo}
                    onChange={(ev) => { const n = Number(ev.target.value); if (Number.isInteger(n) && n >= 1 && n <= 50) aplicar(atualizarExcecao(malha, i, capacidadePadrao, { capacidade: n })) }} />
                </label>
              )}
              <label className={`${rotuloCampo} col-span-2`}>Motivo
                <input id={`excecao-motivo-${i}`} value={e.motivo ?? ''} placeholder="ex.: data alterada pelo responsável" title="Anotação para lembrar por que a data mudou" className={campo}
                  onChange={(ev) => aplicar(atualizarExcecao(malha, i, capacidadePadrao, { motivo: ev.target.value }))} />
              </label>
            </div>
            <div className="mt-2 flex items-center justify-between gap-2">
              <p className="text-xs text-amber-900">
                {e.tipo === 'mover' ? `${formatarBR(e.data)} → ${formatarBR(e.para)}` : formatarBR(e.data)}
                {e.turno ? ` · ${ROTULO_TURNO[e.turno]}` : ''}{e.rotulo ? ` · ${e.rotulo}` : ''}
              </p>
              <button type="button" title="Remove esta exceção" onClick={() => aplicar(removerExcecao(malha, i, capacidadePadrao))}
                className="inline-flex min-h-9 items-center gap-1 rounded-lg px-2 text-xs font-semibold text-red-700 transition-colors hover:bg-red-50">
                <Trash2 className="h-3.5 w-3.5" /> Remover
              </button>
            </div>
          </li>
        ))}
      </ul>
      <div className="mt-2 flex flex-wrap gap-2">
        <button type="button" title="Leva uma ocorrência para outra data, com o mesmo turno, horário e quantidade" onClick={() => aplicar(adicionarExcecao(malha, 'mover', hoje, capacidadePadrao))} className={botao}>
          <MoveRight className="h-4 w-4" /> Mover uma data
        </button>
        <button type="button" title="Tira os turnos de uma data" onClick={() => aplicar(adicionarExcecao(malha, 'cancelar', hoje, capacidadePadrao))} className={botao}>
          <CalendarX2 className="h-4 w-4" /> Cancelar uma data
        </button>
        <button type="button" title="Acrescenta um dia extra, fora da repetição, com a quantidade que você escolher" onClick={() => aplicar(adicionarExcecao(malha, 'extra', hoje, capacidadePadrao))} className={botao}>
          <CalendarPlus className="h-4 w-4" /> Adicionar dia extra
        </button>
      </div>
      {problemas.length > 0 && (
        <ul role="alert" className="mt-3 space-y-1 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-xs text-red-800">
          {problemas.map((p) => <li key={p}>{p}</li>)}
        </ul>
      )}
    </section>
  )
}
