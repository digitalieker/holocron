# Processo e estado atual

## Objetivo

Construir no repositório `digitalieker/holocron` um sistema de gestão jurídica baseado nos fluxos observados no Astrea. A primeira versão deve funcionar localmente com os dados reais da exportação. Após o teste local, incorporar as personalizações do usuário. A interface do produto deve ter identidade própria.

## Estado verificado em 09/12/2026

- Projeto local nesta pasta com `app.py`, `index.html` e `README.md`.
- Servidor HTTP na interface local `127.0.0.1:8765`, com leitura do ZIP por `zipfile` e `csv`.
- Telas de listagem, pesquisa e detalhes de processos, contatos e usuários, protegidas por sessão. Lista paginada em grupos de 30 registros, com carregamento adicional e filtro de status para processos. Consulta inicial do Financeiro com entradas, honorários e despesas.
- Backup total isolado: 2.050 processos, 2.455 contatos e 11 usuários. Leitura conjunta do total e dos três diferenciais em ordem cronológica: 2.061 processos, 2.458 contatos e 11 usuários.
- Exportação contém identificadores, logins e perfis de usuários. O cabeçalho de `Usuário.csv` não apresenta campo de senha.
- Importação das 11 contas pendentes para SQLite, login local, ativação por convite e envio de convites via SMTP configurado estão no código. Os dados jurídicos ainda são lidos diretamente do ZIP e não são gravados no banco.
- Nenhuma ficha completa com ações, importação jurídica persistente ou integração de e-mail configurada foi verificada nesta versão. Até implementar permissões por perfil e sigilo, as APIs de dados do protótipo são restritas ao administrador inicial.
- Usuário temporário de importação solicitado. Sua criação e remoção automática dependem do importador persistente e da autenticação, ainda inexistentes nesta versão.
- Ativação inicial implementada no código para `tomas@djuricadvocacia.com`. Hostinger informada pelo usuário; envio usa `smtp.hostinger.com:465` com SSL e pede a senha da caixa no terminal, sem armazená-la. SMTP simulado em teste; envio real ainda não verificado. Convites aos demais permanecem bloqueados até haver permissões por perfil e sigilo.
- Código e documentação publicados no repositório remoto `digitalieker/holocron` em 09/12/2026, pela conexão GitHub. A listagem da raiz remota foi conferida. O repositório local desta pasta ainda não possui `.git`, portanto alterações futuras exigem sincronização explícita.

## Próximas verificações

1. Executar `python app.py` e percorrer as três telas no navegador.
2. Conferir a fidelidade dos campos e relações com os arquivos em `astrea/exploracao-2026-11/dados/`.
3. Implementar autenticação e armazenamento local antes de habilitar alterações nos registros.
4. Mapear operações dos botões e formulários por área com as capturas, registrando comportamento observado e lacunas.
5. Manter código e documentação sincronizados com o GitHub, sem publicar banco, ZIP ou registros reais.

## Histórico resumido

| Data | Registro |
|---|---|
| 09/12/2026 | Usuário escolheu o repositório vazio `digitalieker/holocron` como destino. |
| 09/12/2026 | Inspecionados backup total e referências locais. Criado visualizador local inicial. |
| 09/12/2026 | Usuário pediu uso de dados reais, especialmente usuários e senhas. Confirmados usuários, sem campo de senha na exportação. |
| 09/12/2026 | Iniciada documentação persistente baseada nos arquivos e no código. |
| 09/12/2026 | Sessão autenticada do Astrea acessada no Chrome; observados menu, lista de processos e formulário de inclusão, registrados em `ASTREA-OBSERVADO.md`. |
| 09/12/2026 | Testado em banco temporário o ciclo de importação de contas, convite, ativação e login. Envio de e-mail e fluxo completo no navegador ainda não testados. |
| 09/12/2026 | Lista de Processos e Casos passou a mostrar colunas, status, nomes dos clientes associados e carregamento adicional. Sintaxe Python e JavaScript conferida; API autenticada testada com banco temporário (1.822 ativos, página de 30, associação de clientes). Fluxo visual no navegador ainda pendente. |
| 09/12/2026 | Ficha de leitura passou a buscar tarefas, eventos, audiências, históricos, documentos, honorários e despesas pelo código do processo. Endpoint autenticado testado com registro do backup, incluindo 10 históricos. Fluxo visual no navegador ainda pendente. |
| 09/12/2026 | Ficha do contato passou a listar seus processos e casos pelo identificador do cliente. Endpoint autenticado testado com contato que aparece em 119 processos do backup. |
| 09/12/2026 | Leitura passou a combinar o backup total e os diferenciais de 31/10, 02/11 e 05/11 pelo código, prevalecendo a última versão. Conferidos os 81 processos do último diferencial; todos coincidem com a leitura final. Ausência de registro no diferencial não equivale a exclusão. |
| 09/12/2026 | Publicados os arquivos de código e documentação no repositório `digitalieker/holocron`; listagem remota da raiz conferida. Banco e backups ficaram fora da publicação. |
| 09/12/2026 | Adicionada saída da sessão com revogação do token no banco local. Teste de autenticação e revogação passou em banco temporário. |
| 09/12/2026 | Consulta financeira inicial: 789 entradas, 348 honorários e 6 despesas após combinação dos backups. Teste HTTP retornou dados ao administrador e 403 a outro usuário. Interface ainda não conferida visualmente devido ao isolamento de rede entre sessões de execução e navegador. |
| 09/12/2026 | Configurado envio inicial por SMTP da Hostinger, com senha solicitada no terminal. Teste de envio simulado passou; nenhum e-mail real foi enviado. |
