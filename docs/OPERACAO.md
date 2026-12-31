# OPERAÇÃO — validação do motor

> A execução local é `npm run gate`. A sequência abaixo é lida e conferida contra
> `package.json:12`; os nomes descrevem o que é verificado, não substituem o script.

| # | Comando | Finalidade |
| --- | --- | --- |
| 1 | `segredos` | Segredos fora do Git |
| 2 | `typecheck` | Tipos |
| 3 | `test` | Regressão automatizada |
| 4 | `servidor:teste` | Servidor: organizações isoladas, login, mensagens, agendador e trava de envio |
| 5 | `test:fuso:berlim` | Fuso independente |
| 6 | `denominacao` | Linguagem genérica |
| 7 | `markdown-cru` | Texto de tela limpo |
| 8 | `fontes` | Fontes declaradas |
| 9 | `contagem` | Catálogo consistente |
| 10 | `generico` | Motor configurável |
| 11 | `generico:autoteste` | Mordida da generalidade |
| 12 | `guarda-vivo:autoteste` | Mordida de nomes vivos |
| 13 | `selo:autoteste` | Mordida do selo |
| 14 | `doc:regras:conferir` | Catálogo gerado |
| 15 | `doc:comandos` | Comandos documentados |
| 16 | `arquitetura` | Fronteiras do código |
| 17 | `datas` | Calendário e fuso |
| 18 | `crescimento` | Limites de tamanho |
| 19 | `tamanho-docs` | Rotação documental |
| 20 | `auditoria` | Ataque adversarial |
| 21 | `regras-mestras` | UX obrigatória |
| 22 | `tempo` | Desempenho de geração |
| 23 | `build` | Pacote publicável |
| 24 | `imagem` | Exemplo visual |
| 25 | `citacoes` | Referências vivas |
| 26 | `ordem-do-gate` | Ordem documentada |
| 27 | `selo:gravar` | Estado aprovado |

Depois de publicar, execute os `vivo:*` adequados no navegador. A auditoria `refazer` não é parte
do gate: ela preserva o alerta sobre a demonstração histórica sem alterar o que já foi publicado.
