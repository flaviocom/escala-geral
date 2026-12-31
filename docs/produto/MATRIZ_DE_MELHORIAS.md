# Matriz de melhorias — escala dos porteiros → escala-geral

> Cadeia: [`AGENTS.md`](../../AGENTS.md) → [`ESTADO.md`](../../ESTADO.md) → **você está aqui**.
> Inventário medido em 31/12/2026 no código de `flaviocom/escala-porteiros` em `origin/main 5b19a0c`
> (81 commits desde 20/08/2026, quando o escala-geral nasceu). O escala-geral partiu de
> `origin/main 8fe9c68`.

Legenda da coluna **Agora**: ✅ entregue nesta entrega (PR 1 da SOL-20261229-83) · 🟡 parcial ·
⏳ próxima entrega (SOL filha registrada).

| id | Melhoria | Origem nos porteiros | Antes | Agora | Onde ficou |
|---|---|---|---|---|---|
| M01 | Login por código de 6 dígitos no WhatsApp, sessão de 30 dias | `scripts/vps/api_escalas.py` (PR #18) | ausente | ✅ | `servidor/escala_geral.py` (`Codigos`, `/api/auth/*`), `armazem.py` (sessões só como hash) |
| M02 | Acesso local em um clique | `sessao-local.ts`, `atalhos-admin.ts` | ausente | — | substituído pelo M01 (mesma decisão dos porteiros, DEC-20261229-69) |
| M03 | Cadastro unificado de pessoas | `pessoas-unificadas.ts` | ausente | ✅ | `armazem.gravar_cadastro`, tela `PainelOrg` |
| M04 | Contatos só no servidor | `contatos-privados.ts` | ausente | ✅ | `orgs/<org>/cadastro.json`, nunca publicado |
| M05/M06 | Pessoas públicas e chaves privadas | `pessoas-publicas.ts`, `chaves-privadas.ts` | ausente | ✅ | `armazem.preparar_dado_publico` (lista permitida) |
| M07 | Várias escalas | `EscalasPrivadas.tsx` | ausente | ✅ | várias organizações × várias escalas, modelos prontos (`servidor/modelos.py`) |
| M08 | Editor de mensagens com objetivo, sugestão e prévia | `EditorDeLembretes.tsx`, `mensagens.py`, `motor_modelo.py` | parcial | ✅ | `servidor/mensagens.py`, `motor_modelo.py`, aba **Mensagens** |
| M09 | Aviso de alteração: 5 min e silêncio 22h–6h | `disparo.py` | ausente | ✅ | `agendador.diferencas`, `acumular_pendencias`, `_alteracoes` |
| M10 | Véspera 18h, resumo segunda 8h, sem repetir | `disparo.py` | parcial | ✅ | `agendador._escala` + `registro-agendador.json` |
| M11 | Trava do remetente e dos destinos | `avisos_whatsapp.py` | parcial | ✅ | `servidor/envio.py` (`Saida`) |
| M12 | Imagem do mês no grupo, prévia na véspera, cancelar | `divulgacao.py`, `CartaoDivulgacao.tsx` | ausente | ✅ | `agendador._mensal`, `imagem.py`, aba **Imagem do mês** |
| M13 | Publicar pelo servidor, com teste antes | `publicador-local.ts`, `/api/admin/publish` | ausente | ✅ | `destino-servidor.ts`, botão **Testar publicação** |
| M14 | Endereço único do administrador | `redirecionar-admin.ts` | ausente | ✅ | `escalas.charmway.com.br/#/admin`. O link antigo do Pages segue com o painel por token, por preservação |
| M15–M17 | Motor ótimo, motor anual (versão 3), métricas anuais | `otimizador.ts`, `gerador.ts`, `metricas-anuais.ts` | parcial | ⏳ | próxima entrega |
| M18 | Trava da documentação contra os números do motor (PR #25) | `fatos-do-motor.ts` + teste | parcial | ⏳ | próxima entrega, junto com o motor 3 |
| M19/M20 | Rodízio por dia da semana e exceções por data | `tipos.ts`, `RODIZIO_E_EXCECOES.md` | ausente | ⏳ | próxima entrega |
| M21/M22 | Vagas por dia e turno; editor da malha numa tela | `capacidades-malha.ts`, `EditorDaMalha.tsx` | parcial | 🟡 | vagas por regra e horários exatos pela aba Malha; a tela única fica para a próxima entrega |
| M23/M24 | Período sugerido e rótulos de meses | `periodo-sugerido.ts`, `rotulos-meses.ts` | parcial | 🟡 | a sugestão herdada continua; o ajuste do último dia sem turno fica para a próxima |
| M25 | Privacidade no build | `vite-privacidade-publica.ts` | ausente | 🟡 | a privacidade passou ao servidor (o build não carrega mais contato); o portão de build fica para a próxima |
| M26 | CI de testes em pull request | `.github/workflows/testes.yml` | ausente | ✅ | `.github/workflows/testes.yml` (Node 22 + Python 3.12) |
| M27 | Gate ampliado | `package.json` | 26 passos | ✅ | 27 passos, com `servidor:teste` no 4º |
| N01 | Várias organizações isoladas | (novo) | — | ✅ | `armazem.exigir_acesso`, 404 cruzado provado em teste |
| N02 | Página inicial e demonstração com reinício e mensagens simuladas | (novo) | — | ✅ | `src/produto/Produto.tsx`, `servidor/semente.py` |
| N03 | Migração preservadora da demonstração antiga | (novo) | — | ✅ | organização `demo-condominio-exemplo`, com os 183 turnos idênticos (teste `test_migracao_preserva_a_demonstracao_antiga`) |
| N04 | SHA publicado exposto | (novo) | — | ✅ | `GET /api/versao` e rodapé da página inicial |
