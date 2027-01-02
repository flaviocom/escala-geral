# Envio real e acesso aberto — decisão DEC-20261231-08

> Cadeia: [`AGENTS.md`](../../AGENTS.md) → [`ESTADO.md`](../../ESTADO.md) →
> [Arquitetura](ARQUITETURA.md) → **você está aqui**.
> Vizinhos: [Implantação](IMPLANTACAO.md) · [Guia de uso](GUIA_DE_USO.md) · [Prova ao vivo](PROVA_AO_VIVO.md).
> Entrega da SOL-20261231-64 (filha da SOL-20261229-83), 31/12/2026.

## A decisão do dono

Flavio, 31/12/2026, 19:52 (horário de São Paulo), registrada como **DEC-20261231-08**:

> "Pode deixar ligado para quem testar e cadastrar números para enviar mensagens de testes e de
> efetivação, realmente. Só que, quando nós formos vender em ampla escala o sistema, é claro que nós
> vamos pegar uma VPS dedicada para isso. Essa é a parte que eu imagino, porque senão a nossa VPS vai
> ficar com muita coisa, né? Projetos: cada escala gerada é um grupo de pessoas, 1 site
> administrativo e o site de divulgação da escala, mas pode deixar liberado o cadastro de pessoas e
> envio de mensagens da escala geral".

Até essa data, o envio real só alcançava o número do dono (final 2614), por uma lista branca
(`ESCALA_GERAL_DESTINOS_PERMITIDOS`), com opção de redirecionar tudo a ele
(`ESCALA_GERAL_REDIRECIONAR`). O login só aceitava números da lista `ESCALA_GERAL_CONTAS_LIBERADAS`
ou de quem já administrava uma organização. **As três foram removidas do código e da configuração
de produção.** O número do dono passou a ser um número como qualquer outro, sem exceção nem
preferência.

## A visão do produto

Para o Flavio, cada escala gerada é **um grupo de pessoas**, **um site administrativo** (o painel da
organização, em `#/admin`) e **o site de divulgação da escala** (o link público `#/e/<org>/<escala>`).
O escala-geral é o lugar em que qualquer pessoa monta isso sozinha: entra com o próprio WhatsApp,
cria a organização, cadastra as pessoas e as escalas e passa a mandar as mensagens de verdade.

## Como fica o acesso

1. Qualquer número de WhatsApp pede o código em **Entrar**. O código vai **só ao próprio número que
   pediu**. Quem digita o código prova que é dono do número.
2. Na primeira entrada, a pessoa cria a sua organização e vira a primeira administradora.
3. Limites contra abuso dos pedidos de código (`servidor/escala_geral.py`, classe `Codigos`):

| Limite | Valor |
|---|---|
| Por número | 3 pedidos em 15 minutos e 10 por dia |
| Por origem (endereço de quem pede, vindo do Traefik) | 10 pedidos por hora |
| No servidor inteiro | 300 pedidos por hora |
| Tentativas por código | 5; o código vale 5 minutos e serve uma vez |

## Quem recebe mensagem

A conferência que substituiu a lista branca é `Armazem.motivo_destino` (`servidor/armazem.py`). Ela é
chamada pela `Saida` (`servidor/envio.py`) antes de cada envio real, no servidor e no agendador.

| Destino | Recebe? | Autorização gravada |
|---|---|---|
| Telefone de pessoa **ativa** no cadastro da própria organização | sim | `pessoa cadastrada na organização` |
| Telefone de administrador da própria organização | sim | `administrador da organização` |
| Grupo (`…@g.us`) cadastrado numa escala da organização (na escala da mensagem, quando informada) | sim | `grupo cadastrado na escala` |
| Número que pediu o código de acesso | sim, só o código | `código de acesso ao próprio número que o pediu` |
| Número fora do cadastro, de outra organização, pessoa inativa ou grupo não cadastrado | **não** | estado `bloqueado`, motivo `destino não cadastrado nesta organização` |

Valem as mensagens de teste (**Enviar teste**, para você ou para uma pessoa do cadastro), os
lembretes de véspera, o resumo semanal, o aviso de alteração depois da publicação, a imagem do mês
no grupo e a prévia aos administradores. Cada registro em `saida.jsonl` grava o estado, o motivo da
autorização (`autorizacao`) e o identificador da mensagem devolvido pelo WhatsApp (`id`). O
redirecionamento não existe mais. O isolamento entre organizações continua: o cadastro de uma
organização nunca autoriza mensagem de outra.

## A demonstração continua simulada

Organização com `demo: true` nunca envia: a `Saida` devolve `simulado` antes de qualquer conferência,
mesmo com o servidor em modo real. O `#/demo` e as três organizações de exemplo continuam assim.

## Salvaguardas

| Salvaguarda | Como funciona | Onde |
|---|---|---|
| Limite diário por organização | 300 mensagens por dia, no fuso da organização (`ESCALA_GERAL_LIMITE_DIARIO`). Conta o que foi enviado e o que ficou incerto. Códigos de acesso não contam. Desde 01/01/2027 (SOL-20261231-75) a conta fica num arquivo pequeno, `contagem-diaria.json` (um item por organização: dia e total), em vez de reler todo o `saida.jsonl` a cada envio; na primeira vez de cada organização o total do dia é semeado do histórico. A aba **Agenda e envios** mostra "Hoje: X de 300" e avisa quando o limite é atingido | `envio.py` · `PainelEscala.tsx` |
| Não quero receber (opt-out) | Toda mensagem a uma pessoa leva no rodapé um link `/api/receber/<token>`. A página mostra a situação e um botão; só o botão (POST) muda algo, porque a pré-visualização de link do WhatsApp faz GET. O mesmo link serve para voltar a receber. Vale para todas as organizações. Desde 01/01/2027 (SOL-20261231-76) o token é um identificador opaco de 22 caracteres, sem o telefone (antes ia o telefone em base64, que ficava nos logs do Traefik); `links-receber.json` liga o identificador ao HMAC do telefone e aos 4 últimos dígitos. Os links antigos, já enviados, continuam valendo. O identificador deriva de uma chave que fica na pasta de dados (`segredo-links.key`), e o arquivo `nao-receber.json` guarda só um HMAC do telefone (sem a chave, não dá para descobrir os números). O cadastro mostra "pediu para não receber" | `envio.py` (`NaoReceber`) · `escala_geral.py` · `PainelOrg.tsx` |
| Silêncio das 22h às 6h | Nada automático sai nessa faixa, no fuso da organização; o agendador nem tenta. Lembrete só pode ser marcado entre 06:00 e 21:30 (a margem cobre o cron de 2 em 2 minutos). O código de acesso e o teste pedido na hora continuam saindo, como antes | `envio.py` · `mensagens.py` · `agendador.py` |
| Sem repetição | Cada envio do agendador tem uma chave e nunca sai duas vezes; resposta ambígua do WhatsApp (500, 502, 504, tempo esgotado) vira `incerto` e não é repetida | `agendador.py` · `envio.py` |
| Remetente conferido | Antes do primeiro envio, a instância da Evolution precisa estar conectada e pertencer ao número esperado (`EVOLUTION_NUMERO_SUFIXO`) | `envio.py` |
| Falha fechada | Sem a conferência de cadastro (autorizador ausente) nada sai | `envio.py` |

## Mensagens antigas

A liberação vale para mensagens novas. Medido em 31/12/2026, às 19:59 SP, antes da implantação:
`saida.jsonl` tinha 21 registros e nenhum `bloqueado` (1 código enviado e 20 simulados), então não
havia fila velha para disparar. Nada reenvia registro antigo: o agendador só olha lembretes que
vencem agora.

A organização de prova da SOL-20261229-83 tem 7 pessoas com números fictícios (finais 0900 a 0906)
e lembretes de véspera e resumo semanal ligados. Para nenhum terceiro receber mensagem nesta
liberação, esses lembretes foram desligados nela antes da implantação. O registro está na
[prova ao vivo](PROVA_AO_VIVO.md).

## VPS atual agora, VPS dedicada depois

Esta fase usa a **VPS compartilhada atual** (a mesma da Evolution e do Traefik), com a linha de
WhatsApp padrão do produto e sem gasto novo. Quando o Flavio decidir vender em ampla escala, o
escala-geral migra para uma **VPS dedicada**, para não sobrecarregar a atual. Esse plano está
registrado como **SOL-20261231-69** (prazo 31/03/2027 18:00 SP) e só começa quando ele decidir.
