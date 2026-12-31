# Prova ao vivo — 31/12/2026 (SOL-20261229-83, entrega 1)

> Cadeia: [`ESTADO.md`](../../ESTADO.md) → [Arquitetura](ARQUITETURA.md) → **você está aqui**.
> Medido entre 18:57 e 19:10 SP em `https://escalas.charmway.com.br`, com o commit `f18a5cd` da
> branch implantado na VPS antes do merge. Depois do merge, a implantação passa ao SHA da `main`,
> conferido por `GET /api/versao`.

## Login, organização nova e isolamento (roteiro executado na VPS)

| Verificação | Resultado |
|---|---|
| Pedido do código para o número do dono (`/api/auth/codigo`) | 200. O código chegou ao WhatsApp do dono pelo remetente padrão e foi lido de volta na Evolution |
| Entrada com o código (`/api/auth/entrar`) | 200, sessão ativa até 30/01/2027 (30 dias), `demo: false` |
| Organização criada | `plantao-hospitalar-vila-nova` (tipo saúde) |
| Escalas criadas | 3, de modelos diferentes: plantão 12h dia e noite (virada da meia-noite), recepção e equipe de eventos |
| Cadastro | 7 pessoas fictícias, telefones `5511900000900`–`906`, nas 3 escalas |
| Testar publicação e publicar | 200/200 nas 3 escalas, com 122, 86 e 18 turnos |
| Link público sem telefone | sim (`pessoas.json` público sem dígitos de telefone nem campo `telefone`) |
| Sessão de demonstração lendo a organização real | **404** (organização) e **404** (cadastro) |
| Dono lendo e publicando na organização de demonstração | **404** e **404** |
| Sem sessão | **401** |
| Prévia de mensagem (véspera) | 3 exemplos. Ex.: "Olá, Aline! … *Turno:* Dia · *Horário:* 07:00–19:00" |
| Sugestão de texto por objetivo | 200, origem `motor` (LiteLLM da VPS), sem erro de variável |
| Imagem do mês | PNG válido, 601.701 bytes |
| Agendador simulado: véspera 18h | 11 mensagens, todas `simulado` |
| Agendador simulado: véspera do último dia | inclui `mensal-previa` aos administradores, `simulado` |
| Trava | `modo: real`, liberado só `****2614` |

Achado da própria prova, corrigido no mesmo PR: a primeira publicação gerava "aviso de alteração"
para todos. Agora só conta como alteração o que estava dentro do período já publicado. O teste
`test_primeira_publicacao_e_meses_novos_nao_sao_alteracao` ficou vermelho antes do conserto e
verde depois.

## Capturas (navegador real)

Pasta [`docs/evidencias/2026-12-31-produto/`](../evidencias/2026-12-31-produto/): página inicial,
demonstração, mensagens, imagem do mês e link público da segunda organização, no computador e no
celular (390×844).

## Escala dos porteiros intacta (só leitura)

O `escala-admin` está ativo desde 04:32 UTC de 31/12, antes deste trabalho. A linha do
`disparo.py --agendado` no cron segue presente e igual. Nenhum `.py` de `/root/escala_lembrete` foi
alterado depois da implantação. A divulgação mensal `mensal:2027-01` saiu às 18:00 SP
(`enviado`, HTTP 201).
