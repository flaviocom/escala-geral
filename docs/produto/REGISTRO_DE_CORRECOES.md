# Registro de correções — escala-geral

> Cada correção registra: **antes**, **depois**, **o que mudou**, **por quê**, **quem**, **como** e
> **quando** (hora de São Paulo). Entrada nova vai no topo. Nada é apagado.

## 01/01/2027 — `.graphifyignore` publicado (SOL-20261231-70)

- **Antes:** a `main` local do FGOPC tinha 1 commit que nunca subiu (`b6d3357`, de 09/09/2026) e
  estava atrás da `origin/main`. O `git pull --ff-only` do fechamento da SOL-20261231-66 falhava.
- **Depois:** o commit foi reaplicado sobre a `origin/main` num ramo limpo e publicado por PR. A
  `main` local foi alinhada à `origin/main`, sem perder nada (o conteúdo está no PR mesclado).
- **O que mudou:** entrou o `.graphifyignore` (tira do grafo de código a saída de build, os
  arquivos minificados e o `node_modules`) e o `.gitignore` passou a ignorar `graphify-out/`.
- **Por quê:** não era lixo. Medido em 09/09/2026: 33% do grafo deste repositório era artefato de
  build — os "centros" do grafo eram símbolos de bundle minificado (`_h`, `o`, `Y`, `n`). A
  documentação (`docs/`) continua no grafo de propósito.
- **Quem:** Claude Code (sessão despachada pelo lançador, lote `escala-geral-lote-20270101`).
- **Como:** `git cherry-pick b6d3357` sobre a `origin/main`. O único conflito foi no `.gitignore`:
  as duas linhas novas (a de `servidor/dados/`, da entrega 1, e a de `graphify-out/`) foram
  mantidas. Depois do merge, a `main` local voltou a apontar para a `origin/main`.
- **Quando:** 01/01/2027, noite (SP).
