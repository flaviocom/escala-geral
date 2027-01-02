# ESTADO — escala-geral

> **Onde o projeto está agora.** Documento vivo: sobrescrito, não acumulado.
>
> **Última atualização:** 02/09/2026 · **Fuso:** America/São_Paulo
>
> **Roteador:** [`AGENTS.md`](AGENTS.md) · **Pendências:** [`BACKLOG.md`](BACKLOG.md)
> **Registro completo do dia de nascimento** (feito/aprendido/ajustado/solicitado/não atendido/não
> decidido/pendências, os dois repositórios): [`escala-porteiros/docs/handoff/HANDOFF_2026-08-20.md`](https://github.com/flaviocom/escala-porteiros/blob/main/docs/handoff/HANDOFF_2026-08-20.md)

## 🔐 01/01/2027, 22h — contador diário, link de opt-out opaco e captura do motor v3 (SOL-20261231-75, -76 e SOL-20270101-93)

O limite diário passou a ler um contador pequeno (`contagem-diaria.json`) em vez de reler todo o
`saida.jsonl` a cada envio. O link "não quero receber" não leva mais o telefone em base64: agora é um
identificador opaco, e os links antigos já enviados continuam funcionando. A tela do motor v3 (Malha
com exceções por data e a aba Conferir) foi capturada no Chrome real. Antes, depois e motivo:
[`docs/produto/REGISTRO_DE_CORRECOES.md`](docs/produto/REGISTRO_DE_CORRECOES.md) · capturas:
[`docs/evidencias/2027-01-01-motor-v3/`](docs/evidencias/2027-01-01-motor-v3/LEIAME.md).

## 🧠 01/01/2027 — motor versão 3 e exceções por data (SOL-20261231-61 e SOL-20261231-62)

O botão «Gerar escala» passou a usar o motor versão 3 do escala-porteiros: 24 versões, busca local por
limiar, equilíbrio no ano inteiro, rodízio por dia da semana lido do publicado, todas as sequências no
mesmo dia contadas e o juiz da aba Conferir na escolha. A aba Malha ganhou as exceções por data
(cancelar, mover, dia extra). A documentação do motor tem um bloco gerado pelo próprio motor e
conferido no CI. Tudo em [`docs/produto/MOTOR_V3.md`](docs/produto/MOTOR_V3.md); a pesquisa de
campeões está em [`docs/superpowers/specs/PESQUISA_2027-01-01-campeoes-de-escalas.md`](docs/superpowers/specs/PESQUISA_2027-01-01-campeoes-de-escalas.md).

## 🧹 01/01/2027 — `.graphifyignore` publicado (SOL-20261231-70)

O único commit local que nunca tinha subido (`.graphifyignore`, 09/09/2026) foi publicado por PR e
a `main` local do FGOPC voltou a ser igual à `origin/main`. Antes/depois, motivo e método:
[`docs/produto/REGISTRO_DE_CORRECOES.md`](docs/produto/REGISTRO_DE_CORRECOES.md).

## 🧭 01/01/2027, noite — pesquisa dos campeões pronta; motor v3 começa (SOL-20261231-62 / -61)

A pesquisa externa dos campeões de software de escalas (Brasil e mundo) está auditada em
[`docs/superpowers/specs/PESQUISA_2027-01-01-campeoes-de-escalas.md`](docs/superpowers/specs/PESQUISA_2027-01-01-campeoes-de-escalas.md).
Ela entra na `main` **junto com o primeiro PR de código que orienta**: a entrega 2 (motor v3,
auditoria estatística, trava da documentação, rodízio por dia da semana, exceções por data e editor
da malha), neste ramo `claude/motor-v3-0101`. Fonte a portar: `escala-porteiros` PRs #21, #22 e #25
(`src/dominio/fatos-do-motor.ts`, `scripts/atualizar-doc-motor.mjs`). Já feito hoje: PR #4
(`.graphifyignore`) e PR #5 (ajustes da prova: rótulo, ícone, sessão da demonstração, botões).

## 📤 31/12/2026, noite — envio real e cadastro liberados (SOL-20261231-64, DEC-20261231-08)

Por decisão do Flavio (DEC-20261231-08, 19:52 SP), quem testar o produto entra com qualquer número,
cria a sua organização, cadastra pessoas e manda mensagens reais. A trava "só 2614"
(`ESCALA_GERAL_DESTINOS_PERMITIDOS`), o redirecionamento ao dono e a lista de contas liberadas
saíram do código e do `.env` de produção. Agora recebe quem está no cadastro da própria organização
(pessoa ativa, administrador ou grupo da escala); o número do dono é tratado como qualquer outro.
Entraram: limites de pedido de código por número, por origem e no servidor; limite de 300 mensagens
por organização por dia, mostrado na tela; link "não quero receber" no rodapé, com volta; silêncio
das 22h às 6h para o que é automático; registro com `autorizacao` e `id` da mensagem. A
demonstração continua simulada. Achado e corrigido: o agendador do cron lia uma pasta de dados
vazia. A VPS dedicada fica para quando o Flavio decidir vender em escala (SOL-20261231-69).
Detalhe: [`docs/produto/ENVIO_REAL.md`](docs/produto/ENVIO_REAL.md). Testes do servidor: 68.

## 🚀 31/12/2026 — produto com várias organizações e escalas (SOL-20261229-83, entrega 1)

O escala-geral agora tem um servidor próprio em **https://escalas.charmway.com.br**. A página
inicial apresenta o produto. A demonstração (`#/demo`) traz três organizações de exemplo, permite
reiniciar os dados e mostra as mensagens simuladas. O painel (`#/admin`) usa entrada por código no
WhatsApp, com sessão de 30 dias. Cada escala tem um link público (`#/e/<org>/<escala>`). O site
antigo no GitHub Pages segue igual: mesmos arquivos, mesmo `#/admin` por token.

Entraram desta vez: várias organizações isoladas (404 cruzado), cadastro unificado com telefone só
no servidor, modelos prontos de escala, "Testar publicação" com prévia, editor de mensagens por
objetivo com sugestão e prévia, véspera às 18h, resumo de segunda às 8h, imagem do mês no grupo
com prévia e opção de cancelar, aviso de alteração com 5 minutos de espera e silêncio entre 22h e
6h, e a trava de envio (só o número do dono passa; demonstração sempre simulada). O motor versão
3, a auditoria estatística anual e a trava da documentação contra os números do motor ficam para
a **entrega 2**.

- Arquitetura: [`docs/produto/ARQUITETURA.md`](docs/produto/ARQUITETURA.md) · Implantação e
  operação: [`docs/produto/IMPLANTACAO.md`](docs/produto/IMPLANTACAO.md) · Guia:
  [`docs/produto/GUIA_DE_USO.md`](docs/produto/GUIA_DE_USO.md) · Matriz de melhorias:
  [`docs/produto/MATRIZ_DE_MELHORIAS.md`](docs/produto/MATRIZ_DE_MELHORIAS.md) · Prova ao vivo:
  [`docs/produto/PROVA_AO_VIVO.md`](docs/produto/PROVA_AO_VIVO.md)
- Testes: 435 do site/motor (vitest) + 55 do servidor (`npm run servidor:teste`); gate com 27 passos
  verde; CI nova em [`.github/workflows/testes.yml`](.github/workflows/testes.yml).
- Escala dos porteiros: nada foi alterado no serviço, no cron, nos dados nem na configuração deles
  (conferido só por leitura).

## ✅ 02/09/2026 — gate e portabilidade corrigidos

O fork herdava 32 passos, incluindo handoffs e solicitações próprios da operação da Escala de
Porteiros. Isso fazia o `npm run gate` apontar para documentos que este motor genérico nunca teve.
O gate agora contém **26 proteções que pertencem ao Escala Geral**, descritas e conferidas em
[`docs/PORTOES.md`](docs/PORTOES.md) e [`docs/OPERACAO.md`](docs/OPERACAO.md). A documentação de
operação dos porteiros continua no repositório de origem; não foi copiada nem apagada.

Os scripts que compilam o domínio em Node também deixaram de gravar entradas dentro de
`node_modules`. Eles compilam em memória, ancorados na raiz do projeto: funciona com npm, pnpm,
junction e cache externo. A prova cobriu contagem, auditoria, tempo e build. A auditoria adversarial
executou 21 ataques, com zero achados; os 26 portões, typecheck, 432 testes e build foram rodados
novamente nesta revisão.

`npm run refazer` continua fora do gate por escolha documentada: os 83 turnos de divergência são da
escala de demonstração publicada, gerada por versão anterior do algoritmo. Não se reescreve escala
real publicada para calar um verificador. O comando permanece como alerta histórico para uma futura
decisão explícita de migração, não como garantia do motor atual.

## Em uma frase

**Nasceu hoje** (S-068/S-069, escala-porteiros), a partir da trilha genérica já provada sem texto
de cliente. Site e área administrativa no ar. Duas telas que faltavam no produto original (malha e
mensagem configuráveis) já construídas, testadas e publicadas. **Horário real** (regra máxima do
dono) implementado, coexistindo com o período — **6 rodadas de auditoria independente**, a última
(6ª) **fechada sem defeito real** (a 4ª achou 4 defeitos, a 5ª achou 1 regressão da própria correção
da 4ª + 1 lacuna, ambas corrigidas e reverificadas). Também corrigido, ao vivo: o cartão de pessoa
do Elenco ganhou o mesmo indicador "editar"/"fechar" que a Malha já tinha, e o editor de
identidade/logotipo foi movido para o topo de "Gerar escala" (estava escondido, achado duas vezes).
**Não está mais zerada** — carrega o elenco (16 pessoas), a malha e a escala reais do
`escala-porteiros` (183 turnos, 01/03–31/12/2026), pedido explícito do dono para que quem for testar
o produto parta de algo real, não de uma tela vazia. Ver "Dado real de demonstração" abaixo.

## Onde ficou hoje, ao final desta sessão

`Horário real, sempre Brasília` (P2.1/P2.5) — o dono não aceita "período fixo" nem "horário
fixo": tela pode registrar hora exata (`HH:mm`, texto puro, nunca `Date`), e o motor bloqueia por
SOBREPOSIÇÃO de intervalo, inclusive quando o horário atravessa a meia-noite (plantão 22h–06h,
por exemplo). **4ª auditoria independente** (cega, mandada a refutar) achou 4 defeitos reais nesse
refactor — todos corrigidos, com teste de regressão reproduzindo o cenário exato de cada um:

1. 🔴 CRÍTICO — `turnoNaJanela` (`malha.ts`) colapsava a janela quando o horário virava a noite
   (23h–01h): a checagem de sobreposição assumia `fim > ini`. Corrigido com partição do intervalo
   em pedaços que não cruzam meia-noite (`segmentosDoIntervalo`).
2. 🔴 CRÍTICO — `Admin.tsx` aceitava a entrada que detonava o item 1, sem validação nenhuma.
   Corrigido: `horaFim < horaInicio` (vira a noite) é aceito de propósito; `horaFim === horaInicio`
   (sem leitura sensata) é rejeitado com mensagem visível.
3. 🟡 MÉDIO — `conferencia-independente.ts` usava `.some()` para "dia marcado", enquanto a regra D9
   (`regras.ts`) usa `.every()` — assimetria que fazia a régua "independente" não ver um furo que a
   régua principal via. Corrigido: mesmo critério nas duas.
4. 🟡 MÉDIO — `AbaAjustar.tsx` tinha "SANTA CEIA" cravado em vez do nome editável do evento
   (`turno.rotulo`). Corrigido.

432/432 testes (era 428), typecheck limpo, `npm run generico` limpo, build limpo.

**5ª auditoria** (verificação cética das 4 correções acima) achou 2 coisas reais — uma delas é uma
**regressão introduzida pela própria correção do item 1**: o comentário da correção do vira-a-noite
assumia que `fim === ini` era impossível porque a tela impedia — verdade só para `EventoSemEscala`
(`Admin.tsx`), falsa para `RegraMalha` (`AbaMalha.tsx`, campo de texto livre, sem validação nenhuma).
Provado ao vivo: uma regra de malha com início igual a fim bloqueava o dia inteiro em qualquer outro
evento, sem relação nenhuma. **Corrigido na ORIGEM** (`segmentosDoIntervalo` em `malha.ts` agora
trata início-igual-a-fim como intervalo vazio, não importa de onde o dado vem — não depende mais de
nenhuma validação de tela específica), mais defesa em profundidade em `AbaMalha.tsx` (`type="time"`
+ aviso inline). Também fechada a paridade D9×conferência independente que faltava na direção
contrária (evento removido da config depois de gerar). 435/435 testes (era 432), typecheck/gate/
build limpos.

**6ª auditoria** (verificação cética desta correção): **FECHADA, sem defeito real** — só um
comentário desatualizado em `tipos.ts`, corrigido. Ver `BACKLOG.md` P1.16.

**Correção de UX, ao vivo:** o Flavio apontou que o cartão de pessoa do Elenco não tinha indicador
de abrir/fechar, ao contrário do cartão de evento da Malha ("editar"/"fechar"). Corrigido —
`CartaoPessoa` ganhou o mesmo rótulo. Ver `BACKLOG.md` P1.17.

## Dado real de demonstração (20/08/2026)

Pedido do dono: *"eu quero que você colocasse nesse site escala geral os mesmos dados da escala de
porteiros... a pessoa tem que partir de alguma coisa para entender como é o funcionamento."*
Confirmado com ele antes de copiar (real × fictício) — escolheu **real**.

- `pessoas.json`: as 16 pessoas reais (nome, ativo/fora, restrições) — cópia exata do publicado em
  `escala-porteiros`. Nenhum telefone copiado (nenhum cadastrado na fonte).
- `config.json`: malha real (dom manhã+noite · qua noite · sáb noite · 1º sáb tarde ENSAIO),
  `capacidadePadrao: 3` real, evento "Santa Ceia" de 16/08 convertido do formato antigo
  (`santaCeia: [data]`) para `EventoSemEscala`. **Identidade mantida GENÉRICA de propósito**
  ("Escala de plantões" / "Plantonista") — a demonstração prova que o motor roda dado real de igreja
  sob marca qualquer, não que este repositório é uma cópia da igreja.
- `blocos.json`: os 2 blocos reais publicados (histórico importado + gerado pelo motor), 183 turnos,
  01/03 a 31/12/2026 — quem testar já vê uma escala completa e populada, não uma tela vazia.

Confirmado ao vivo, direto do GitHub Pages publicado (não suposição): `pessoas.json` e `blocos.json`
servindo os dados reais, site público mostrando os turnos reais com os nomes reais.

## O que foi feito nesta sessão de fundação

1. **Repositório criado**, público, marcado como Template Repository.
2. **Codebase copiado** do `escala-porteiros` (mesmo `src/dominio`, mesmos testes, mesmo motor de
   geração) — 407 testes reaproveitados, todos verdes desde o primeiro build.
3. **Dado zerado no nascimento**: `pessoas.json` e `blocos.json` vazios; `config.json` com
   identidade genérica ("Escala de plantões", vocabulário "Plantonista"). Carregado com dado real
   de demonstração depois, ver "Dado real de demonstração" acima.
4. **`AbaMalha.tsx`** — tela nova: dias, turnos, horário informativo, recorrência (semanal / a cada
   N dias / N-ésima ocorrência do mês), rótulo, vagas por evento. Edita `config.malhaPadrao.regras`
   direto, sem tocar código.
5. **`AbaMensagem.tsx`** — tela nova: dois modelos de lembrete (resumo semanal, véspera), barra de
   formatação (negrito/itálico/riscado + emojis) e pré-visualização que renderiza a sintaxe oficial
   do WhatsApp de verdade, não só mostra o texto cru.
6. **`malha.varredura.test.ts`** — 200 malhas sintéticas semeadas (dias esparsos, 1-3 turnos por
   dia, as três formas de recorrência, elencos de 6 a 26 pessoas): **zero falhas** nas duas réguas
   (catálogo duro + conferência independente). Onde impossível, declara com motivo — nunca
   meia-escala.
7. **Publicado**: site e admin ao vivo, build limpo, 409/409 testes.
8. **Auditoria independente** disparada (agente cego, mandado a refutar) — ver o resultado no
   próximo registro deste arquivo ou em `BACKLOG.md` se achou algo.

## O que NÃO foi feito ainda (fora de escopo, registrado)

- **Onboarding sem credencial do GitHub para o comprador.** Exige backend + banco multi-tenant —
  pendência de pesquisa registrada em `escala-porteiros/docs/FASE2.md` (P4.y), não neste repo.
- **Componente de teste para as telas** (React, clique/preenchimento) — cobertas por typecheck e
  pela varredura de domínio, mas sem teste de interação de tela ainda. Ver `BACKLOG.md` P2.2.

## Como retomar

1. Leia [`AGENTS.md`](AGENTS.md) e [`BACKLOG.md`](BACKLOG.md).
2. `npm install && npm run gate`.
3. Site: https://flaviocom.github.io/escala-geral/ · Admin: .../#/admin (sem token para testar).
