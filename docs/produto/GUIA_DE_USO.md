# Guia de uso — para quem administra

> Cadeia: [`AGENTS.md`](../../AGENTS.md) → [`ESTADO.md`](../../ESTADO.md) → **você está aqui**.

## Conhecer sem cadastro

Abra `https://escalas.charmway.com.br/#/demo`. Você entra como administrador de três organizações
de exemplo: uma igreja com duas escalas, um hospital com plantão de 24 horas e recepção, e um
condomínio. Os telefones são fictícios e nenhuma mensagem sai. Tudo aparece em **Mensagens
simuladas**. O botão **Reiniciar dados** volta tudo ao início.

## Entrar

1. Acesse **Painel** e digite o número do WhatsApp com DDD. Qualquer número pode entrar: o código
   chega no próprio WhatsApp e, na primeira vez, você cria a sua organização.
2. Digite o código de 6 dígitos que chegou. Ele vale por 5 minutos.
3. A sessão vale 30 dias naquele aparelho. Para encerrar antes, use **Sair**.

## Criar a organização

Em **Suas organizações**, informe o nome e o tipo e clique em **Criar**. Na página da organização
você encontra:

- **Identidade:** título, subtítulo, cor, logotipo (até 300 KB) e fuso horário. Os lembretes saem
  no horário desse fuso.
- **Administradores:** quem pode entrar pelo código.
- **Cadastro de pessoas:** um cadastro para todas as escalas, com nome de exibição, nome completo,
  como chamar, WhatsApp, situação ativa ou inativa e as escalas de que a pessoa participa. O link
  público mostra só o nome de exibição.

## Criar uma escala

Em **Nova escala a partir de um modelo**, escolha uma opção: portaria de igreja, equipe de som,
plantão 24 horas, equipe de trabalho, eventos ou começar do zero. Escolha também o formato das
mensagens, neutro ou o da igreja. Tudo continua editável depois: dias, horários exatos (inclusive
os que viram a meia-noite) e vagas por turno.

## Montar e publicar

Na aba **Montar e publicar**:

1. **Elenco e Malha:** quem participa, as restrições de cada um, os dias e os turnos.
2. **Gerar escala:** o motor distribui as pessoas, e a conferência independente revisa cada regra.
3. **Publicar → Testar publicação:** confere tudo e grava só a prévia. O link público não muda.
4. **Publicar:** a escala entra no ar no link. Quem teve turno alterado recebe aviso 5 minutos
   depois, nunca entre 22h e 6h.

## Mensagens

Na aba **Mensagens**, cada lembrete tem as opções **Ligado**, **Horário** e **Dias antes** (ou os
dias de envio, no caso do resumo semanal), além do **Objetivo e tom**.

- **Sugerir texto** escreve uma mensagem a partir do objetivo. Revise o texto antes de salvar.
- **Ver prévia** mostra a mensagem preenchida com pessoas e turnos reais da escala.
- **Enviar teste** manda uma única mensagem de teste, de verdade, para você ou para a pessoa do
  cadastro escolhida ao lado. Só recebe quem está no cadastro desta organização.
- Cada alteração de texto guarda a versão anterior.

## Agenda, envios e imagem do mês

- **Agenda e envios:** mostra os próximos envios dos 14 dias seguintes e o histórico, com o estado
  de cada mensagem (simulado, não saiu ou enviado). **Simular** mostra o que sairia num dia e numa
  hora escolhidos. O quadro do alto mostra quantas mensagens a organização já usou do limite de
  300 por dia.

## Quem recebe as mensagens

As mensagens saem de verdade para as pessoas ativas do cadastro, para os administradores e para o
grupo cadastrado na escala. Número fora do cadastro não recebe. Nada automático sai entre 22h e
6h. Cada mensagem traz no rodapé um link para a pessoa deixar de receber (ou voltar a receber);
quem pediu para sair aparece no cadastro como "pediu para não receber". Regras completas:
[Envio real e acesso aberto](ENVIO_REAL.md).
- **Imagem do mês:** mostra a imagem que vai ao grupo no último dia do mês às 18h. A prévia chega
  aos administradores na véspera. Use **Cancelar envio deste mês** para impedir o envio.
