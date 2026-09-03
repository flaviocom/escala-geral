# OPERAÇÃO — validação do motor

> A execução local é `npm run gate`. A sequência abaixo é lida e conferida contra
> `package.json:12`; os nomes descrevem o que é verificado, não substituem o script.

| # | Comando | Finalidade |
| --- | --- | --- |
| 1 | `segredos` | Segredos fora do Git |
| 2 | `typecheck` | Tipos |
| 3 | `test` | Regressão automatizada |
| 4 | `test:fuso:berlim` | Fuso independente |
| 5 | `denominacao` | Linguagem genérica |
| 6 | `markdown-cru` | Texto de tela limpo |
| 7 | `fontes` | Fontes declaradas |
| 8 | `contagem` | Catálogo consistente |
| 9 | `generico` | Motor configurável |
| 10 | `generico:autoteste` | Mordida da generalidade |
| 11 | `guarda-vivo:autoteste` | Mordida de nomes vivos |
| 12 | `selo:autoteste` | Mordida do selo |
| 13 | `doc:regras:conferir` | Catálogo gerado |
| 14 | `doc:comandos` | Comandos documentados |
| 15 | `arquitetura` | Fronteiras do código |
| 16 | `datas` | Calendário e fuso |
| 17 | `crescimento` | Limites de tamanho |
| 18 | `tamanho-docs` | Rotação documental |
| 19 | `auditoria` | Ataque adversarial |
| 20 | `regras-mestras` | UX obrigatória |
| 21 | `tempo` | Desempenho de geração |
| 22 | `build` | Pacote publicável |
| 23 | `imagem` | Exemplo visual |
| 24 | `citacoes` | Referências vivas |
| 25 | `ordem-do-gate` | Ordem documentada |
| 26 | `selo:gravar` | Estado aprovado |

Depois de publicar, execute os `vivo:*` adequados no navegador. A auditoria `refazer` não é parte
do gate: ela preserva o alerta sobre a demonstração histórica sem alterar o que já foi publicado.
