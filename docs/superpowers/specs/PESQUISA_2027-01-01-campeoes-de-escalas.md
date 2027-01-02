# Pesquisa Padrão Ouro — campeões de software de escalas, Brasil e mundo (SOL-20261231-62)

> **Data:** 01/01/2027 (SP) · **Quem:** Claude Code, lote `escala-geral-lote-20270101`
> **Pesquisa externa independente:** Gemini Deep Research (modo Neon), conversa
> `gemini.google.com/app/01c61f285eb4c183`, 219 fontes com endereço direto.
> **Relatório bruto, preservado como veio:** [`PESQUISA_2027-01-01-campeoes-de-escalas-bruto.md`](PESQUISA_2027-01-01-campeoes-de-escalas-bruto.md)
> **Pesquisa anterior, mesmo tema, outra pergunta:** métodos de rostering (GRASP, Jain, validador),
> `escala-porteiros/docs/superpowers/specs/PESQUISA_2026-08-07-metodos-rostering.md` — esta não a repete.

## Como foi feita (e o que falhou no caminho)

1. **Varredura local antes:** o Cofre tinha `Pesquisa-Metodos-de-Rostering-Comparados` (algoritmos),
   e nada sobre preço e recursos dos concorrentes. Por isso, pesquisa nova.
2. **API do Gemini recusou** (HTTP 429, cota zero no plano gratuito). Caiu-se para o app do Gemini no
   Chrome real do Flavio (perfil padrão), Deep Research ligado.
3. **Primeira conversa falhou** ("alta demanda, capacidade máxima"), uma nova tentativa também; a
   segunda conversa, limpa, rodou e entregou o relatório.
4. **Auditoria por amostra:** seis afirmações que sustentam decisões foram conferidas na página
   oficial (tabela abaixo). Tudo o que não foi conferido fica marcado como *não conferido*.

## Auditoria das afirmações que sustentam decisão (conferida em 01/01/2027)

| # | Afirmação do relatório | Página oficial | Resultado | Trecho literal |
|---|---|---|---|---|
| A1 | When I Work custa US$ 2,50/usuário/mês (um local) e inclui geração automática no plano de entrada | wheniwork.com/pricing | ✅ confirmado | "pricing starts at just $2.50 per user per month for single-location teams" · "What you get in Essentials: … Auto Scheduling" |
| A2 | Connecteam anuncia distribuir por igual os turnos impopulares | connecteam.com/employee-scheduling-app/auto-scheduling/ | ✅ confirmado | "Evenly distribute unpopular shifts across the team" |
| A3 | Connecteam só libera a geração automática no plano Expert | mesma página | ❓ não conferido (a página não diz o plano) | — |
| A4 | Deputy posiciona o chat próprio contra o WhatsApp | help.deputy.com (Messaging FAQs) | ❓ não conferido (HTTP 403 ao buscar) | — |
| A5 | LouveApp: 10 vagas grátis por ministério, geração automática, WhatsApp nos planos pagos | louveapp.com | ❓ não conferido (página montada no navegador; o texto não veio) | — |
| A6 | Timefold separa "Balance time worked" de "Balance shift count" | docs.timefold.ai | ❓ não conferido (guia citado deu 404) | — |
| A7 | Ministry Scheduler Pro cobra SMS à parte, US$ 0,02 por mensagem | ministryschedulerpro.com/pricing | ✅ confirmado | "Optional SMS features are billed separately at $0.02 per SMS message sent or received." |
| A8 | Ministry Scheduler Pro custa US$ 50/mês até 100 voluntários | mesma página | ❓ não conferido (o cartão mostra "Up to $ / month" sem número) | — |

**Leitura honesta:** 3 de 8 confirmadas, 0 refutadas, 5 não conferidas por limitação da página (não
por contradição). Preços de terceiros (diretórios, comparativos de concorrentes) continuam com `[?]`
no bruto. Nenhuma decisão abaixo depende só de afirmação não conferida.

## O que o mercado mostra (síntese própria)

- **Os líderes mundiais** (When I Work, Deputy, Homebase, Sling, 7shifts, Connecteam, Planday,
  Humanity) cobram por usuário ou por local, pensam a semana (não o ano), escondem a geração
  automática nos planos de cima (exceto When I Work, A1) e mandam avisos pelo aplicativo próprio.
  Nenhum documenta um saldo anual de equidade, e nenhum tem link público sem login.
- **Os nichados** resolvem o que os líderes não resolvem, cada um num pedaço: médicos (QGenda,
  Lightning Bolt) equilibram a carga ao longo de meses, a preço de empresa; igrejas (Ministry
  Scheduler Pro, Planning Center) fazem rodízio de voluntários, com SMS pago à parte (A7); segurança
  (TrackTik, Celayix) cobre posto 24 h e substituição.
- **No Brasil**, o ponto eletrônico (Sólides/Tangerino, Pontomais, Secullum, Nexti, Oitchau) domina
  12x36, 6x1 e 5x2, mas com escala cíclica fixa e WhatsApp só para bater ponto; o nicho de igreja
  (LouveApp, IDE Escalas) é o único que usa WhatsApp para a escala — e cobra por isso (A5, não conferido).

## Mapa copiar / incrementar / superar

| Decisão | Inspiração | Como entra no escala-geral | Onde |
|---|---|---|---|
| **Copiar** — geração automática no plano de entrada | When I Work (A1) | já é assim: "Gerar escala" é de todos | — |
| **Copiar** — turno impopular distribuído por igual | Connecteam (A2) | métrica de domingos, feriados e noites por pessoa, com desvio da média | SOL-20261231-61 (auditoria estatística) |
| **Copiar** — motivos explícitos de elegibilidade | Deputy (5 verificações) | cada atribuição diz por que a pessoa podia e por que foi escolhida | SOL-20261231-61 |
| **Incrementar** — ciclos brasileiros prontos | Secullum, Nexti | 12x36, 6x1 e 5x2 como modelos da malha, sem configuração técnica | SOL-20261231-61 (editor da malha) |
| **Superar 1** — equidade visível ANTES de publicar | ninguém documenta | painel do rascunho com contagem por dia da semana, máximo de quartas seguidas e repetições | SOL-20261231-61 |
| **Superar 2** — saldo anual | só médicos caros (QGenda, Lightning Bolt) | motor v3 carrega o saldo do ano e preserva o passado | SOL-20261231-61 |
| **Superar 3** — explicação de cada atribuição | ninguém | cartão "por que esta pessoa" | SOL-20261231-61 |
| **Superar 4** — WhatsApp nativo sem cobrar à parte | LouveApp cobra; MSP cobra SMS (A7) | já entregue (SOL-20261231-64): véspera, resumo semanal, aviso de alteração | — |
| **Superar 5** — link público sem login | líderes cobram por usuário com login | já entregue (SOL-20261229-83); o ícone e o rótulo corrigidos na SOL-20261231-63 | — |

## Algoritmo (o que os fornecedores revelam)

Só o Deputy documenta o caminho (montar os turnos vazios e depois preencher por uma lista de
verificações); os demais anunciam "IA" sem fórmula. A literatura aberta (Timefold, OR-Tools, citada
no bruto, **não conferida** — A6) sugere otimização do mês inteiro com penalidade pelo saldo anual
acumulado — o que o motor v3 dos porteiros já faz por busca por limiar. **Decisão:** portar o motor v3
dos porteiros (que já tem prova) em vez de trocar de técnica; trocar de solver não é pedido nem tem
medição que o justifique.

## Pendências desta pesquisa

- A3, A4, A5, A6 e A8 seguem não conferidas (limite da página, não contradição). Conferir no
  navegador quando uma decisão passar a depender delas.
