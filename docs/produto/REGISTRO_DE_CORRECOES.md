# Registro de correções — escala-geral

> Cada correção registra: **antes**, **depois**, **o que mudou**, **por quê**, **quem**, **como** e
> **quando** (hora de São Paulo). Entrada nova vai no topo. Nada é apagado.

## 01/01/2027 — ajustes vistos na prova ao vivo (SOL-20261231-63)

Quem: Claude Code (lote `escala-geral-lote-20270101`). Quando: 01/01/2027, noite (SP). Como:
caso vermelho primeiro (teste que falha), depois o conserto, depois o gate inteiro (`npm run gate`)
e a conferência no site publicado.

| # | Antes (medido) | Depois | O que mudou e por quê |
|---|---|---|---|
| 1 | O plantão de 12 h do hospital de exemplo mostrava **"MANHÃ / DIA"** e **"NOITE / NOITE"** em cada cartão da tela pública. | Mostra **"DIA · 07:00–19:00"** e **"NOITE · 19:00–07:00"**. Nome de evento ("Culto de domingo") continua com o período em cima. | A comparação antiga (`rotulo !== type`) diferenciava maiúsculas e não sabia que "Dia" também é nome de período. Nova regra única em `src/utils/rotuloTurno.ts`, usada pela tela (`ScheduleTable.tsx`) **e** pela imagem do WhatsApp (`EscalaImagem.tsx`), para as duas não divergirem. |
| 2 | `GET /favicon.ico` → **404**; a aba não tinha ícone. | `favicon.svg` e `favicon.ico` em `public/` e `<link rel="icon">` no `index.html`. | O servidor já sabia servir `/favicon.ico`; faltava o arquivo. Um teste (`src/favicon.test.ts`) cobra os arquivos e o link. |
| 3 | Abrir a demonstração no mesmo aparelho **substituía** a sessão real (mesmo cookie `eg_sessao`): o administrador voltava ao painel como visitante e precisava pedir outro código. | A demonstração tem cookie próprio (`eg_demo`) e rotas próprias (`#/demo/admin/...`). A tela avisa o modo pelo cabeçalho `X-Escala-Sessao: demo`; sem ele vale sempre a sessão real. Sair da demonstração não derruba a real. | `servidor/escala_geral.py` (`COOKIE_DEMO`, `_nome_cookie`), `src/produto/api.ts` (`emDemonstracao`, `rotaPainel`), `Produto.tsx`, `PainelOrg.tsx`, `PainelEscala.tsx`. Testes: `test_demonstracao_nao_substitui_a_sessao_real_no_mesmo_aparelho` e `test_modo_demo_nunca_usa_o_cookie_real`. |
| 4 | No painel herdado (aba de montar a escala), **"Ver o site"** levava a `#/`, a página inicial do produto, e **"Sair"** só "trancava o cofre" do modo antigo do GitHub Pages — no produto não fazia nada. | "Ver o site" abre o link público **desta** escala; o botão de sair volta à organização (na demonstração, à organização de exemplo). | `DestinoServidor` ganhou `linkDoSite` e `aoSair` (`src/admin/destino-servidor.ts`); sem destino (GitHub Pages) o comportamento antigo continua igual. |
| 5 | Achado durante esta prova: trocar de uma escala para outra pelo link mantinha o erro da anterior na tela até recarregar. | O erro é limpo a cada troca. | `src/produto/VistaPublica.tsx`. |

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
