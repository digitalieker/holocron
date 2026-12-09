# Mapa visual dos fluxos jurídicos

Fonte principal: `D:\Holocron - Djuric Advocacia\astrea\exploracao-2026-11\` e decisões em `D:\Holocron - Djuric Advocacia\levantamento-astrea\`. Conferido em 09/12/2026. O diagrama descreve o produto a construir, não o estado implementado.

## Da entrada do cliente ao acompanhamento

```mermaid
flowchart TD
    C[Contato ou cliente] --> A[Atendimento]
    A --> R[Registros e documentos]
    A --> H[Honorários e timesheets]
    A --> K[Caso]
    A --> P[Processo]
    K --> P
    P --> M[Andamentos e histórico]
    M --> T[Tarefa, prazo, evento ou audiência]
    T --> G[Agenda e Kanban]
    H --> F[Fatura e financeiro]
```

O caso preserva sua identidade quando dá origem a processo, conforme decisão do Holocron. A mesma atividade vinculada ao processo aparece na ficha, na Agenda e no Kanban. Um andamento pode dar origem a uma atividade, sujeita à confirmação humana quando houver sugestão automatizada.

## Da prestação do serviço ao recebimento

```mermaid
flowchart TD
    A[Atendimento ou processo] --> H[Honorários]
    A --> D[Despesa reembolsável]
    H --> F[Itens a faturar]
    D --> F
    F --> S[Escolher cliente, caso ou processo]
    S --> E[Fatura emitida]
    E --> L[Lançamento a receber]
    L --> X[Fluxo de caixa]
```

Os arquivos locais descrevem agrupamento por cliente e timesheets no Astrea. Para o Holocron, o usuário definiu faturamento por cliente, caso ou processo e informou que o escritório não usa timesheet. A emissão de boleto aparece no fluxo do Astrea e dependerá de uma integração própria no Holocron.

## Visão conjunta com o financeiro

```mermaid
flowchart TD
    C[Cliente] --> A[Atendimento]
    A --> K[Caso ou processo]
    K --> J[Atividades e documentos]
    K --> H[Honorários]
    K --> D[Despesas do cliente]
    H --> F[Itens a faturar]
    D --> F
    F --> S[Faturar por cliente, caso ou processo]
    S --> E[Fechar fatura]
    E --> R[Contas a receber]
    R --> X[Recebimento]
    X --> FC[Fluxo de caixa]
    K --> I[Indicadores jurídicos]
    FC --> IF[Indicadores financeiros planejados]
```

O Financeiro também registra saídas, entradas avulsas e transferências entre contas. Essas operações alimentam o fluxo de caixa sem precisar nascer de um processo.

## Áreas vistas na navegação

| Núcleo | Áreas |
|---|---|
| Trabalho diário | Área de trabalho, Agenda, Kanban, Workflows, Alertas |
| Jurídico | Contatos, Atendimentos, Processos e Casos, Publicações, Documentos |
| Gestão | Financeiro, Indicadores, Administração e perfil |
| Assistência | Peças jurídicas e Jurisprudência |

## O que ainda precisa de validação no sistema aberto

- Resultado após salvar formulários, filtros combinados, ações em lote e operações de risco.
- Regras de permissão por perfil e efeitos dos acessos Público, Privado e Equipe.
- Resultado de buscas automáticas, geração de documento padrão e integração financeira.

O protótipo local atualmente implementa consulta de três tabelas e ativação de contas. Os diagramas representam o fluxo planejado com base nas referências, sem afirmar que cada operação já funciona.
