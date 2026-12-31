# Implantação e operação do servidor

> Cadeia: [`AGENTS.md`](../../AGENTS.md) → [`ESTADO.md`](../../ESTADO.md) →
> [Arquitetura](ARQUITETURA.md) → **você está aqui**.

## Onde roda

Esta tabela descreve só a infraestrutura que já existia. A implantação não trouxe gasto novo.

| Item | Valor |
|---|---|
| Endereço | `https://escalas.charmway.com.br` (registro A criado em 31/12/2026 na zona `charmway.com.br`, pela API do cPanel) |
| Máquina | a VPS compartilhada, a mesma da Evolution e do Traefik |
| Serviço | systemd `escala-geral`, ouvindo em `172.19.0.1:18790` (ponte interna do Docker) |
| HTTPS | Traefik, arquivo `/opt/traefik/dynamic/escala-geral.yml`, certificado Let's Encrypt |
| Firewall | regra `ufw` na interface `docker_gwbridge` para a porta 18790, igual à do `escala-admin` (sem ela o Traefik devolve 504; medido em 31/12/2026) |
| Código | `/opt/escala-geral/app`, um clone do repositório público fixado num commit |
| Dados | `/opt/escala-geral/dados` (chmod 700): organizações, sessões, registros e `saida.jsonl` |
| Configuração | `/opt/escala-geral/app/servidor/.env` (chmod 600). Os nomes estão em [`servidor/env.exemplo`](../../servidor/env.exemplo) |
| Agendador | cron `*/2 * * * *` → `servidor/escala_geral.py --agendador`, com saída em `/opt/escala-geral/agendador.log` |
| Versão no ar | `GET /api/versao` → `sha` |

🔒 **Separado dos porteiros.** O serviço, a porta, a pasta, os dados, o `.env` e a linha do cron
são próprios. Nada em `/root/escala_lembrete`, no `escala-admin` ou no cron dos porteiros é
alterado. O `.env` deste serviço só **aponta** para o arquivo da chave da Evolution, que já existe
na VPS (`EVOLUTION_API_KEY_ARQUIVO=caminho#NOME`). O valor da chave não é copiado.

## Implantar um commit

```sh
# na máquina de quem implanta (chave SSH de implantação da VPS)
ssh root@<vps> 'sh /opt/escala-geral/app/servidor/implantar.sh <sha>'
```

Na primeira vez, clone o repositório em `/opt/escala-geral/app` e crie o `.env` a partir do
exemplo. O `implantar.sh` faz o restante: busca o commit, grava `ESCALA_GERAL_SHA`, instala a
unidade systemd, o arquivo do Traefik e a linha do cron, e reinicia o serviço.

## Conferir que está no ar

```sh
curl -s https://escalas.charmway.com.br/api/versao      # sha igual ao da main
systemctl is-active escala-geral
tail -n 5 /opt/escala-geral/agendador.log               # uma linha JSON a cada 2 minutos
```

## Envio real e acesso aberto (DEC-20261231-08)

Desde a SOL-20261231-64 vale `ESCALA_GERAL_ENVIO=real` sem lista de destinos: recebe quem está no
cadastro da própria organização, e qualquer número entra pelo código. O `implantar.sh` apaga do
`.env` as variáveis antigas (`ESCALA_GERAL_DESTINOS_PERMITIDOS`, `ESCALA_GERAL_REDIRECIONAR`,
`ESCALA_GERAL_CONTAS_LIBERADAS`), que o código não lê mais. O limite diário por organização é
`ESCALA_GERAL_LIMITE_DIARIO` (padrão 300). Para desligar todo envio real de uma vez, troque para
`ESCALA_GERAL_ENVIO=simulado` e reinicie o serviço. Regras: [Envio real e acesso aberto](ENVIO_REAL.md).

⚠️ **Agendador e pasta de dados.** O cron não herda o ambiente da unidade systemd. Até 31/12/2026 o
agendador lia `servidor/dados` (vazia) e nunca via as organizações. Agora o `.env` traz
`ESCALA_GERAL_DADOS` e `ESCALA_GERAL_ORIGEM`, e a linha do cron também fixa a pasta.

**VPS dedicada:** esta fase usa a VPS atual. A migração para uma VPS só do escala-geral acontece
quando o Flavio decidir vender em ampla escala (SOL-20261231-69).

## Reiniciar a demonstração

Pelo botão **Reiniciar dados** em `#/demo` ou por `python3 servidor/escala_geral.py --semear`.
Só as organizações com `demo: true` são apagadas e recriadas.

## Testes

```sh
npm run servidor:teste      # python -m unittest discover -s servidor
npm run gate                # o gate inteiro, com os testes do servidor no 4º passo
```
