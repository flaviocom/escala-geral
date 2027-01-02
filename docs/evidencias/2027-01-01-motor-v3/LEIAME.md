# Evidências — motor v3 na tela (SOL-20270101-93)

> Cadeia: [`ESTADO.md`](../../../ESTADO.md) → [Registro de correções](../../produto/REGISTRO_DE_CORRECOES.md) → **você está aqui**.

Capturadas em 01/01/2027, por volta de 22:10 (SP), por Claude Code, no Chrome real do Flavio (perfil
`Default`, pelo conector do Chrome logado). Nenhum navegador de teste foi usado. Site:
`https://escalas.charmway.com.br`, versão `f56cb92` (motor v3, PR #6), organização de demonstração
"Hospital Exemplo", escala "Plantão de enfermagem". Na demonstração nenhuma mensagem sai.

| Arquivo | O que mostra |
|---|---|
| [`01-malha-excecoes-por-data.png`](01-malha-excecoes-por-data.png) | Aba **Malha**, seção "Exceções por data", com duas exceções: cancelar a noite de 25/01/2027 (motivo: manutenção da ala) e um dia extra em 16/01/2027, de manhã, com 3 pessoas ("Mutirão de vacinação") |
| [`02-conferir-escala-gerada.png`](02-conferir-escala-gerada.png) | Escala gerada de 04/01 a 31/01/2027 e aberta na aba **Conferir por fora**: "As duas conferências concordam: nenhum furo nesta escala". Números: 56 turnos e 113 de 113 vagas preenchidas |

**Por que os números provam as exceções:** 28 dias × 2 turnos = 56 turnos. Cancelar a noite de 25/01
tira 1 e o dia extra acrescenta 1, então continuam 56. Já as vagas mudam: 55 turnos × 2 pessoas + 3
do dia extra = 113. Sem as exceções seriam 112.

A escala foi só gerada na sessão da demonstração. Nada foi publicado.
