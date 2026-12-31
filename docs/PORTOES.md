# PORTÕES — motor Escala Geral

> Fonte executável: `package.json:12`. Esta lista descreve o gate atual do motor genérico, não os
> procedimentos de operação do projeto Escala de Porteiros.

### 1. `segredos`

Impede segredo versionado.

### 2. `typecheck`

Confere os dois projetos TypeScript sem emitir arquivos.

### 3. `test`

Executa a suíte automatizada do domínio e da interface.

### 4. `servidor:teste`

Testes do servidor de várias organizações (Python): isolamento entre organizações, login por
código e sessão de 30 dias, cadastro privado, mensagens, agendador e fuso, silêncio noturno, trava de
envio e demonstração (SOL-20261229-83).

### 5. `test:fuso:berlim`

Repete a prova de data em outro fuso para detectar dependência do relógio local.

### 6. `denominacao`

Impede texto de uma aplicação específica no motor genérico.

### 7. `markdown-cru`

Impede sintaxe Markdown aparecendo como texto literal na interface.

### 8. `fontes`

Confere as fontes externas declaradas no inventário do projeto.

### 9. `contagem`

Compara números escritos com o catálogo de regras compilado do domínio.

### 10. `generico`

Mede se o produto continua configurável, sem termos herdados de um cenário particular.

### 11. `generico:autoteste`

Prova que o portão de generalidade reprova um infrator e aprova uma entrada válida.

### 12. `guarda-vivo:autoteste`

Prova a guarda contra nomes obsoletos em dados e código.

### 13. `selo:autoteste`

Prova que o selo detecta mudança na árvore verificada.

### 14. `doc:regras:conferir`

Confere o catálogo de regras gerado a partir do código.

### 15. `doc:comandos`

Impede comando inexistente na documentação viva.

### 16. `arquitetura`

Confere as fronteiras entre domínio, dados e interface.

### 17. `datas`

Exercita os limites de data, fuso e calendário.

### 18. `crescimento`

Mede crescimento da base contra o limite declarado.

### 19. `tamanho-docs`

Impede documento vivo acima do limite de rotação.

### 20. `auditoria`

Ataca invariantes do domínio, dados e portões com casos infratores.

### 21. `regras-mestras`

Mede tooltips e demais regras de experiência da interface.

### 22. `tempo`

Mede o custo real de gerar uma escala.

### 23. `build`

Produz o pacote de distribuição do site.

### 24. `imagem`

Gera a imagem de exemplo a partir do produto compilado.

### 25. `citacoes`

Confere se as referências `arquivo:linha` dos documentos vivos ainda existem.

### 26. `ordem-do-gate`

Compara esta lista e a operação com a ordem em `package.json`.

### 27. `selo:gravar`

Registra o estado aprovado da árvore após todos os portões anteriores.

## Verificações deliberadamente fora do gate

`refazer` é uma auditoria histórica da escala de demonstração, criada por versão anterior do
algoritmo; não autoriza reescrever dado publicado. `vivo:*` depende de navegador e de publicação e
é executado depois do deploy, nunca como pré-requisito de um gate local.
