# Registro de correções — escala-geral

> Cada correção registra: **antes**, **depois**, **o que mudou**, **por quê**, **quem**, **como** e
> **quando** (hora de São Paulo). Entrada nova vai no topo. Nada é apagado.

## 01/01/2027 — contador diário, link de opt-out opaco e captura do motor v3 (SOL-20261231-75, SOL-20261231-76, SOL-20270101-93)

Quem: Claude Code (sessão despachada pelo lançador). Quando: 01/01/2027, 21:53–22:40 (SP). Como:
os casos de teste vieram primeiro (5 falharam), depois o conserto, depois dois mutantes (os dois
foram pegos), depois o gate inteiro (`npm run gate`: 508 testes da tela, 78 do servidor) e a
conferência no site publicado.

| # | Antes (medido) | Depois | O que mudou e por quê |
|---|---|---|---|
| 1 | A cada envio, `Saida.usadas_hoje` relia o `saida.jsonl` **inteiro** para contar as mensagens do dia. O custo crescia com o arquivo, que nunca é apagado (achado R6 da revisão da SOL-20261231-64). | O limite lê `contagem-diaria.json`, com um item por organização (`{"dia", "n"}`). O saida.jsonl só é lido uma vez por organização, para semear a conta do dia (um servidor que já tinha enviado mensagens hoje não ganha limite novo no meio do dia), ou se alguém perguntar sobre um dia passado. | `servidor/envio.py`: `usadas_hoje`, `_somar_no_dia`, `_contar_no_historico`. O contador só soma `enviado` e `incerto`, como antes, e códigos de acesso continuam fora. Servidor e agendador (cron) são processos diferentes, por isso a gravação usa uma trava de arquivo (`fcntl.flock` na VPS). Testes: `test_limite_diario_nao_rele_o_historico` (troca `ler` por uma função que falha) e `test_limite_diario_semeia_do_historico_antigo_uma_vez`. |
| 2 | O link "não quero receber" era `/api/receber/<telefone em base64>.<assinatura>`. Qualquer pessoa que lesse o log do Traefik recuperava o número (achado R9). Medido no site ao vivo às 22:05: `…/api/receber/NTUxMTkwMDAwMDExMw.ddc7…` é `5511900000113` em base64. | O link novo é `/api/receber/<22 caracteres>`: um identificador opaco derivado do telefone por HMAC com a chave do servidor (128 bits). Não dá para voltar ao número. O mesmo número recebe sempre o mesmo link. | `NaoReceber.token` grava em `links-receber.json` o identificador, o HMAC do telefone e os 4 últimos dígitos (a página mostra `****-1234`); o telefone inteiro não é gravado. `resolver`, `bloqueado_link` e `marcar_link` atendem os dois formatos. A rota em `escala_geral.py` aceita os dois. **Compatibilidade:** os links antigos, já entregues no WhatsApp, continuam abrindo e gravando a preferência (`test_link_antigo_em_base64_continua_valendo`, `test_pagina_com_link_antigo_em_base64`). |
| 3 | A captura ao vivo do motor v3 estava pendente: o navegador não conectou na sessão anterior. | Duas capturas no Chrome real do Flavio (perfil `Default`), em `https://escalas.charmway.com.br`, organização de demonstração "Hospital Exemplo": a aba **Malha** com duas exceções por data (cancelar a noite de 25/01/2027 e um dia extra de 3 pessoas em 16/01/2027) e, depois de gerar de 04/01 a 31/01/2027, a aba **Conferir por fora** com as duas conferências de acordo. | A conferência mostra 56 turnos e 113 vagas, que são 28 dias × 2 turnos − 1 cancelado = 55 turnos de 2 pessoas, mais o dia extra de 3. Ou seja, as exceções entraram na geração. Pasta: [`docs/evidencias/2027-01-01-motor-v3/`](../evidencias/2027-01-01-motor-v3/LEIAME.md). |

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
