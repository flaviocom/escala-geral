# Motor versão 3 — como o escala-geral monta a escala

> **Solicitação:** SOL-20261231-61 (entrega 2 do produto; mãe SOL-20261229-83), com a pesquisa
> SOL-20261231-62 ([`PESQUISA_2027-01-01-campeoes-de-escalas.md`](../superpowers/specs/PESQUISA_2027-01-01-campeoes-de-escalas.md)).
> **Quem:** Claude Code (Opus), a pedido do Flavio. **Quando:** 01/01/2027, horário de São Paulo.
> **Origem do código:** escala-porteiros #21 (`00ef5ef`), #22 (`ac82486`) e #25 (`5b19a0c`).

## Em uma frase

O botão «Gerar escala» agora monta a escala com o mesmo motor que o escala-porteiros usa desde
31/12/2026: olha o ano inteiro para equilibrar a carga, evita que a mesma pessoa caia no mesmo dia da
semana várias semanas seguidas, varia a companhia e só aceita uma versão que passe na aba Conferir.
A tela da malha ganhou as exceções por data (cancelar, mover, dia extra).

## Antes e depois

| | Antes (motor versão 1 do escala-geral) | Depois (motor versão 3) |
|---|---|---|
| Versões geradas por clique | 8 | 24 |
| Escolha da melhor | piso de distância, depois equilíbrio (Jain) | cascata: passa no juiz da aba Conferir → piso → régua de qualidade (sequências, companhia, equilíbrio) |
| Depois de construir | nada | busca local por limiar na escolhida: troca pessoas entre turnos enquanto melhora, sem quebrar regra dura nem baixar o piso |
| Mesmo dia da semana | não era medido | rodízio por dia da semana, lido do que já foi publicado (não zera na virada do período) |
| Sequências no mesmo dia | só a maior contava | **todas** contam (manhã e noite de domingo são sequências diferentes) |
| Companhia | não era medida | peso de companhia; a dupla do fim do período anterior não abre o novo junta |
| Passado | recusado na geração | igual, e agora também conferido pela trava da documentação (tabela abaixo) |
| Exceção por data | só «dia sem escala» | cancelar, mover, dia extra — na mesma tela da malha |
| Documento do motor | texto à mão | bloco gerado pelo próprio motor e conferido no CI |

## Por quê

O escala-porteiros mediu, em 30/12/2026, escalas com a mesma pessoa em 4 ou mais quartas seguidas e a
mesma dupla repetida demais. Os críticos independentes de lá compararam com um otimizador externo
(CP-SAT) e o motor versão 3 empatou ou venceu. O escala-geral nasceu do mesmo código em 20/08/2026 e
estava com o motor antigo; esta entrega traz a correção para o produto.

## Como foi feito

1. **Mesclagem de três vias** do domínio (`src/dominio/`): base = o código no nascimento do escala-geral
   (`84b9678`), um lado = escala-geral hoje, outro lado = escala-porteiros `5b19a0c`. Três conflitos,
   resolvidos à mão: a grade continua aplicando os «dias sem escala» com nome e hora real do
   escala-geral, agora **depois** das exceções por data (a ocorrência movida carrega o horário junto).
2. **O que só o escala-geral tem foi preservado:** hora real (`horaInicio`/`horaFim`), eventos sem
   escala com nome, nome completo e telefone da pessoa, e a recusa de início no passado.
3. **O que era só dos porteiros ficou lá:** as provas com os dados reais deles (histórico de dezembro,
   colunas CP-SAT) e o script de tetos históricos. Vieram as provas do otimizador com elenco sintético
   (`motor-otimo.test.ts`, `rodizio-e-excecoes.test.ts`).
4. **Trava da documentação (fatos do motor):** `src/dominio/fatos-do-motor.ts` gera o ano de referência
   com os dados de demonstração pelo mesmo caminho do botão e escreve o bloco abaixo. O teste
   `fatos-do-motor.test.ts` reprova se o bloco ficar diferente do motor, se alguém copiar a tabela à
   mão fora dele ou se um nome de pessoa aparecer junto de «herdada/seguidas» fora dele.
5. **Tela:** `src/admin/ExcecoesDaMalha.tsx` dentro da aba Malha; a lógica pura é `editor-malha.ts`.

## Como conferir

- `npm run test` — inclui o portão do documento.
- `npm run doc:motor` — regrava o bloco depois de mudar o motor ou os dados de demonstração.
- Na tela: Painel → Montar e publicar → Gerar escala → aba Conferir e aba Estatísticas («Por dia da semana»).

## Limites declarados

- Gerar o **ano inteiro** leva cerca de 5 segundos no computador do FGOPC (medido em 01/01/2027 com os dados de demonstração).
  A tela mostra «Gerando…» enquanto isso.
- Com muita gente por turno e pouca gente no elenco, repetir companhia é inevitável: na demonstração
  (14 pessoas, 3 por turno) cada par se encontra em média 7 vezes no ano. A régua mede e o motor
  minimiza, mas não faz milagre aritmético.

## Resultado medido

<!-- AUTO-INICIO: fatos-do-motor (gerado por `npm run doc:motor`; não edite à mão) -->

**Resultado — 01/01/2027 a 31/12/2027, dados de demonstração (`docs/dados/`), pelo botão «Gerar escala» (24 versões, semente 1, juiz = aba Conferir).**
Este bloco é GERADO pela escala de referência; o teste `fatos-do-motor.test.ts` reprova no CI se ele
ficar diferente do que o motor produz.

- **Sequências de 4+ semanas herdadas do publicado:** nenhuma.
- **Sequências de 4+ semanas criadas no ano:** nenhuma.

| Métrica | **Motor versão 3** |
|---|---|
| Violações de regra dura | **0** |
| Piso de dias entre turnos (com o publicado antes) | **4** |
| Carga anual de quem não tem teto (mín–máx · índice de Jain) | **48–48 · 1,0000** |
| Meses com diferença de carga de 2 ou mais | **3** |
| Máximo de semanas seguidas no mesmo dia, por dia da semana | **dom 2 · qua 1 · sáb 2** |
| Sequências de 4+ semanas no mesmo dia **criadas no ano** | **0** |
| Sequências de 4+ semanas herdadas do publicado | **0** |
| Sequências de exatamente 3 semanas | **0** |
| Avisos Q3 / Q4 | **0 / 0** |
| Par mais repetido (vezes juntos) | **9** |
| Pares juntos 5 vezes ou mais | **91** |
| Dupla exata / trio exato mais repetidos | **0 / 2** |
| Formações exatas repetidas 3 vezes ou mais | **0** |
| Intervalos de exatamente 7 dias | **54** |
| Média de dias entre turnos | **7,73** |
| Maior intervalo de quem não tem teto | **21** |
| Passado preservado (turnos publicados fora do ano intocados) | **sim (183 turnos)** |

<!-- AUTO-FIM: fatos-do-motor -->
