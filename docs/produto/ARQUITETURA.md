# Arquitetura do produto — várias organizações, várias escalas

> Cadeia: [`AGENTS.md`](../../AGENTS.md) → [`ESTADO.md`](../../ESTADO.md) → **você está aqui**.
> Vizinhos: [Implantação e operação](IMPLANTACAO.md) · [Guia de uso](GUIA_DE_USO.md) ·
> [Matriz de melhorias](MATRIZ_DE_MELHORIAS.md) · [Envio real e acesso aberto](ENVIO_REAL.md).
> Entrega da SOL-20261229-83 (31/12/2026); envio real liberado pela SOL-20261231-64.

## Em uma frase

A mesma construção do site atende duas casas. No GitHub Pages, o site antigo segue igual, com três
arquivos JSON e o painel por token. No servidor do produto (`https://escalas.charmway.com.br`), o
site abre o produto: página inicial, demonstração, entrada por código no WhatsApp e painel de
várias organizações. A API fica na mesma origem.

## Camadas

```
navegador ── src/main.tsx ── Pages ou localhost → App + Admin (como sempre)
                         └── produto → src/produto/ (Inicio, Demo, Entrar, PainelOrg, PainelEscala, VistaPublica)
                                         │  fetch /api/... (cookie HttpOnly eg_sessao, mesma origem)
servidor/escala_geral.py ── rotas e conferência de origem
   ├── armazem.py    pastas por organização/escala, cadastro privado, sessões, publicação e prévia
   ├── agendador.py  véspera, resumo semanal, imagem do mês, aviso de alteração (cron */2)
   ├── mensagens.py  modelos com variáveis (origem: porteiros), tipo mensal, horário exato
   ├── motor_modelo.py sugestão por objetivo (LiteLLM da VPS) ou por regras, sem motor
   ├── imagem.py     PNG 1080 px do mês (Pillow)
   ├── envio.py      ÚNICA saída de mensagens: cadastro, opt-out, limite diário, silêncio
   ├── modelos.py    modelos prontos de escala
   └── semente.py    demonstração e migração preservadora
```

O domínio (`src/dominio/`) não mudou. O motor de geração e a conferência independente rodam no
navegador, como antes. O servidor guarda e publica, mas não gera escala.

## Isolamento entre organizações

- **No disco.** `orgs/<org>/…` é a raiz de cada organização. O identificador passa por
  `^[a-z0-9][a-z0-9-]{1,47}$` antes de virar caminho (`armazem.exigir_id`).
- **Na API.** Toda rota `/api/orgs/<org>/…` passa por `Armazem.exigir_acesso`. A sessão precisa
  ser de um administrador daquela organização, e uma sessão de demonstração só entra em organização
  de demonstração. Fora disso a resposta é **404**: quem não administra a organização não fica
  sabendo nem que ela existe.
- **Prova.** O teste `TestHTTP.test_fluxo_completo_e_isolamento_pela_api` cria duas organizações e
  confirma 404 em leitura, cadastro, gravação e publicação cruzados. Ao vivo, a prova está no
  [`ESTADO.md`](../../ESTADO.md).

## Privacidade

Telefone, nome completo e "como chamar" vivem só em `orgs/<org>/cadastro.json`, no servidor. O
arquivo público `pessoas.json` passa pela lista permitida `preparar_dado_publico`, a mesma regra dos
porteiros. Ela só deixa passar `id`, `nome`, `ativo` e `restricoes`, e recusa qualquer texto que
pareça telefone. O registro de saídas guarda o destino mascarado (`****-1234`), exceto na
demonstração, cujos telefones são fictícios.

## Rascunho, prévia e publicação

1. **Rascunho.** Fica no navegador, separado por escala (`definirEscopoRascunho`).
2. **Prévia.** "Testar publicação" grava em `previa/`. O link público não muda. A prévia abre em
   `#/e/<org>/<escala>?previa=1` e exige sessão.
3. **Publicação.** Grava em `publicado/`, numera a versão em `versoes/` (nada é apagado), calcula
   quem teve o turno alterado e deixa o aviso pendente.

## Saída de mensagens (`envio.py`)

Decisão por ordem: demonstração → `simulado`. Modo diferente de `real` → `simulado`. Destino que
não está no cadastro da própria organização (pessoa ativa, administrador ou grupo de uma escala
dela; `Armazem.motivo_destino`) → `bloqueado`. O código de acesso vai só ao número que o pediu.
Depois vêm o opt-out, o silêncio das 22h às 6h e o limite diário por organização. Só então a
Evolution entra, com conferência do número remetente. Sem a conferência de cadastro nada sai.
A lista branca de telefones e o redirecionamento ao dono foram removidos pela DEC-20261231-08
(SOL-20261231-64). Detalhe e salvaguardas: [Envio real e acesso aberto](ENVIO_REAL.md).

## Agendador (`agendador.py`)

- Roda no fuso de cada organização, numa janela de 180 min. Cada envio tem uma chave
  (`org|escala|lembrete|referência|pessoa`), e nenhuma chave sai duas vezes.
- **Imagem do mês.** A prévia vai aos administradores na véspera do último dia. No último dia, a
  imagem vai ao grupo, no horário do lembrete `mensal` (18:00). Se o mês estiver cancelado, nada
  é enviado.
- **Alteração.** O aviso espera 5 minutos sem nova publicação e nunca sai entre 22h e 6h. Se a
  pessoa entra e sai do mesmo turno, as duas mudanças se anulam.
- **Simulação.** `POST …/agenda/simular` roda o agendador numa hora escolhida, sem gravar chave e
  sem enviar nada.
