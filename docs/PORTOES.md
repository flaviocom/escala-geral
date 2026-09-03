# PORTÕES — motor Escala Geral

> Fonte executável: `package.json:12`. Esta lista descreve o gate atual do motor genérico, não os
> procedimentos de operação do projeto Escala de Porteiros.

### 1. `segredos`

Impede segredo versionado.

### 2. `typecheck`

Confere os dois projetos TypeScript sem emitir arquivos.

### 3. `test`

Executa a suíte automatizada do domínio e da interface.

### 4. `test:fuso:berlim`

Repete a prova de data em outro fuso para detectar dependência do relógio local.

### 5. `denominacao`

Impede texto de uma aplicação específica no motor genérico.

### 6. `markdown-cru`

Impede sintaxe Markdown aparecendo como texto literal na interface.

### 7. `fontes`

Confere as fontes externas declaradas no inventário do projeto.

### 8. `contagem`

Compara números escritos com o catálogo de regras compilado do domínio.

### 9. `generico`

Mede se o produto continua configurável, sem termos herdados de um cenário particular.

### 10. `generico:autoteste`

Prova que o portão de generalidade reprova um infrator e aprova uma entrada válida.

### 11. `guarda-vivo:autoteste`

Prova a guarda contra nomes obsoletos em dados e código.

### 12. `selo:autoteste`

Prova que o selo detecta mudança na árvore verificada.

### 13. `doc:regras:conferir`

Confere o catálogo de regras gerado a partir do código.

### 14. `doc:comandos`

Impede comando inexistente na documentação viva.

### 15. `arquitetura`

Confere as fronteiras entre domínio, dados e interface.

### 16. `datas`

Exercita os limites de data, fuso e calendário.

### 17. `crescimento`

Mede crescimento da base contra o limite declarado.

### 18. `tamanho-docs`

Impede documento vivo acima do limite de rotação.

### 19. `auditoria`

Ataca invariantes do domínio, dados e portões com casos infratores.

### 20. `regras-mestras`

Mede tooltips e demais regras de experiência da interface.

### 21. `tempo`

Mede o custo real de gerar uma escala.

### 22. `build`

Produz o pacote de distribuição do site.

### 23. `imagem`

Gera a imagem de exemplo a partir do produto compilado.

### 24. `citacoes`

Confere se as referências `arquivo:linha` dos documentos vivos ainda existem.

### 25. `ordem-do-gate`

Compara esta lista e a operação com a ordem em `package.json`.

### 26. `selo:gravar`

Registra o estado aprovado da árvore após todos os portões anteriores.

## Verificações deliberadamente fora do gate

`refazer` é uma auditoria histórica da escala de demonstração, criada por versão anterior do
algoritmo; não autoriza reescrever dado publicado. `vivo:*` depende de navegador e de publicação e
é executado depois do deploy, nunca como pré-requisito de um gate local.
