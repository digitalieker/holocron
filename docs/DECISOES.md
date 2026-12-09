# Decisões e divergências

## Confirmadas nesta conversa

| Assunto | Decisão | Fonte |
|---|---|---|
| Destino | Criar no repositório `digitalieker/holocron`. | Usuário, 09/12/2026. |
| Sequência | Primeira versão para teste local, seguida de personalizações. | Usuário, 09/12/2026. |
| Dados | Usar a exportação real do Astrea no teste local. | Usuário, 09/12/2026. |
| Registro | Documentar processo, decisões, áreas e funcionalidades com conferência das fontes. | Usuário, 09/12/2026. |
| Acesso de importação | Criar usuário temporário que seja removido automaticamente após a importação. A remoção depende da confirmação de conclusão da importação. | Usuário, 09/12/2026. |
| Ativação inicial | Usar `tomas@djuricadvocacia.com` como endereço do administrador inicial e oferecer a ele o envio dos convites de ativação para os demais usuários importados. | Usuário, 09/12/2026. |
| Faturamento | Permitir faturar por cliente, caso ou processo. | Usuário, 09/12/2026. |
| Timesheet | O escritório não utiliza timesheet. Excluí-lo do fluxo operacional e do faturamento do Holocron para este escritório. | Usuário, 09/12/2026. |

## Encontradas nas especificações locais

O arquivo `D:\Holocron - Djuric Advocacia\levantamento-astrea\DECISOES-CONSOLIDADO.md`, datado de 06/12/2026, reúne 21 áreas e regras globais. As decisões detalhadas ficam nos arquivos `decisoes-*.md` da mesma pasta. Antes de implementar uma regra específica, conferir o arquivo da área e a versão mais recente pertinente.

Exemplos conferidos no consolidado: responsável obrigatório em caso/processo, exclusão lógica, busca sem acentos, acesso por login, agenda em lista como padrão, consulta DataJud/DJEN e documentos de processo vinculados ao SharePoint. Estes itens estão especificados e ainda não funcionam no protótipo local.

## Divergências que exigem conciliação

- O consolidado de 06/12 registra fundo branco e ausência de tema escuro. O histórico anterior do Holocron contém aprovação de tema escuro. Conferir qual decisão prevalece antes da implementação visual definitiva.
- O consolidado de 06/12 registra desenvolvimento local em `D:\Servidor\laragon\holocron`. O protótipo atual usa Python nesta pasta. Definir ambiente final conforme o teste local e as fontes recentes.
- O consolidado descreve ficha de processos com abas. Outras decisões anteriores rejeitaram abas no design. Verificar as decisões específicas por tela antes de fixar a navegação.
- Parte da documentação histórica recomenda reproduzir a disposição do Astrea. A implementação visual final deve ser definida e validada para o Holocron.

Essas divergências não são decisões novas. Registrar a resolução e a fonte quando forem tratadas.

## Faturamento por escopo

Honorários e despesas podem compor uma fatura vinculada ao cliente inteiro, a um caso ou a um processo. Na implementação, o escopo selecionado deverá determinar quais itens elegíveis aparecem e impedir que o mesmo item seja faturado duas vezes. O agrupamento padrão, a inclusão de itens de vínculos relacionados e a emissão de faturas combinadas ainda precisam ser especificados.

## Acesso temporário de importação

O usuário temporário será criado quando existir uma importação persistente e autenticação. Seu uso ficará restrito à importação. A conclusão deverá ser confirmada após gravação e conferência dos registros e relações. Nesse momento, a credencial e as sessões temporárias serão revogadas em uma operação que possa ser repetida com segurança. Uma importação interrompida preserva o acesso temporário para retomada. Os usuários importados permanecem. Como a exportação do Astrea não contém senhas, serão necessárias credenciais novas para os usuários efetivos.

## Ativação inicial dos usuários

Após importar as contas, manter todos os usuários sem acesso até ativação individual. Enviar ao endereço `tomas@djuricadvocacia.com` um link de ativação do administrador, de uso único e prazo limitado. Apenas após validar o acesso à caixa e definir uma senha nova, permitir que ele confira os usuários e seus endereços e envie convites individuais aos demais. O convite não deve conter senha. Cada usuário define a própria senha ao abrir seu link. Registrar envios e ativações e permitir reenviar convites expirados. Se o endereço administrativo não estiver nos dados exportados, associá-lo explicitamente à conta administrativa correta após conferir sua identidade. Não tornar a posse declarada do endereço suficiente para obter acesso.
