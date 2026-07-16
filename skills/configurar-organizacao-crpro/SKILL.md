---
name: configurar-organizacao-crpro
description: >-
  Use quando José ou Otto pedirem para consultar, operar, configurar ou auditar a organização Nexo org2 no CRPro via MCP: contatos, negócios, funis, etapas, tags, métricas, automações e agente de IA. Também use para onboarding ou reorganização de outra organização CRPro, sempre validando a organização autorizada antes de escrever.
version: 2.0.0
author: José Pedro / Hermes Agent
license: MIT
compatibility: "Hermes Agent com acesso HTTPS ao MCP CRPro"
required_environment_variables:
  - name: CRPRO_MCP_TOKEN
    prompt: "Token do MCP CRPro"
    help: "Gere o token no painel CRPro e armazene-o somente no .env do profile."
    required_for: "Autenticação do servidor MCP crpro"
metadata:
  hermes:
    tags:
      - crm
      - crpro
      - nexo
      - mcp
      - whatsapp
      - automacoes
---

# Gerenciar organizações no CRPro via MCP

## Visão geral

Esta skill cobre operação e configuração do CRPro, não apenas onboarding. No Hermes, o servidor MCP chama-se `crpro` e suas tools aparecem como `mcp_crpro_<tool>`; em clientes que não adicionam prefixo, use o nome nativo listado em `reference/catalogo-tools.md`.

O alvo padrão desta instalação é a organização **Nexo org2**. Papel, cobrança,
ID e slug não são versionados: obtenha-os por `list_organizations` em cada
sessão e valide ao vivo se a operação solicitada é permitida.

Leia `reference/organizacao-nexo-org2.md` antes de qualquer alteração estrutural. IDs de funis, etapas, workflows e tools são dados vivos: releia o MCP antes de usá-los.

## Quando usar

- Consultar contatos, negócios, tags, métricas ou situação do atendimento.
- Criar ou mover cards, aplicar tags e manter o Kanban.
- Auditar, criar ou reorganizar funis e estágios.
- Inspecionar ou preparar automações.
- Auditar ou alterar prompt, ajustes, follow-ups e tools do agente de IA.
- Configurar outra organização acessível pelo mesmo token.

**Não use para:** criar conta/organização, cobrança, publicar versão de automação, criar funil de nutrição, enviar uma mensagem arbitrária diretamente a qualquer número ou alterar Instagram. Essas capacidades não existem neste MCP. Uma automação publicada pode conter o nó `enviar_mensagem`, mas isso não equivale a uma tool de envio direto.

## Conexão e segurança

Configuração esperada no Hermes: use o bloco completo em
`templates/hermes-mcp-crpro.yaml`. Ele referencia `${CRPRO_MCP_TOKEN}` e usa
allowlist de 28 tools; `agent_delete_tool` fica fora da exposição padrão.

- O segredo fica somente em `.env` como `CRPRO_MCP_TOKEN`; nunca coloque o valor no `SKILL.md`, repositório, logs, respostas ou comandos exibidos.
- O endpoint de produção documentado ainda deve ser validado antes da migração. Nesta instalação, use `prototipodev` até o teste MCP de produção passar.
- `agent_delete_tool` permanece **fora da allowlist de forma permanente**. Esta distribuição não a habilita nem executa; qualquer exclusão deve ocorrer em procedimento administrativo separado, com aprovação humana explícita.
- Se a tool necessária não aparecer, teste a conexão e os escopos; não tente contornar a autorização.

## Protocolo obrigatório de escopo

Em cada nova operação:

1. Chame `list_organizations`.
2. Para o alvo padrão, localize uma única organização com nome exato `Nexo org2` e confirme ao vivo que o papel permite a operação e que a cobrança não bloqueia a escrita.
3. Use o **ID devolvido nessa chamada**, não um ID salvo, no campo `organization`.
4. Se houver mais de uma organização e o pedido não identificar qual, não escreva até resolver a ambiguidade.
5. Antes de escrever em um recurso, releia o recurso e obtenha IDs atuais.

**Conclusão da etapa:** o alvo, o papel e o estado atual estão confirmados por resposta ao vivo do MCP.

## Níveis de ação

### Leitura — execute sem confirmação

Inclui organizações, funis, contatos, negócios, tags, métricas, workflows, configuração e tools do agente. Resuma somente os dados necessários, minimize PII e identifique a origem como **CRPro MCP**. Nunca despeje uma base de contatos: use busca/filtros, limite inicial de 25 e paginação apenas quando o pedido exigir.

### Escrita operacional explícita — execute e verifique

Se o pedido já especifica ação e alvo, não peça uma segunda confirmação:

- criar negócio;
- mover negócio para uma etapa;
- adicionar tag a contato;
- renomear campo não destrutivo solicitado explicitamente;
- criar pipeline/workflow em **rascunho** conforme estrutura já aprovada.

Antes da chamada, resolva IDs pelo MCP. Depois, releia o estado e reporte o resultado real.

### Escrita estrutural ou com efeito externo — apresente diff e confirme

Exige confirmação específica quando o pedido ainda é exploratório ou quando a ação pode interromper/alterar atendimento:

- arquivar pipeline ou trocar o padrão;
- substituir prompt do agente;
- substituir toda a sequência de follow-ups;
- ligar/desligar agente no WhatsApp;
- ativar/inativar automação publicada;
- mudar provider/modelo;
- executar `agent_import_tools` ou `agent_update_tool`: releia a configuração, mostre o manifesto/diff completo e destaque qualquer `move_kanban`, `add_tag`, `assign_attendant`, `send_catalog`, `send_media`, `schedule_reminder`, notificação ou ação de calendário;
- qualquer exclusão.

Mostre: alvo, estado atual, estado proposto, efeito esperado e rollback possível. “Pode”, “manda”, “faz” ou “ok” após esse diff é confirmação.

## Fluxos operacionais

### Visão geral da operação

1. `list_organizations` para validar o escopo.
2. Em paralelo, quando independentes:
   - `reports_get_metrics` para o período pedido;
   - `crm_list_pipelines`;
   - `crm_list_tags`;
   - `automation_list_workflows`;
   - `agent_get_config` e `agent_list_tools`.
3. Relate separadamente: atendimento, CRM/Kanban, automações e agente de IA.
4. Destaque inconsistências concretas, sem alterar nada por iniciativa própria.

### Contato

1. Prefira `crm_list_contacts` com `search`, `limit: 25` e `offset: 0`, ou `crm_get_contact` quando o usuário já forneceu telefone/ID.
2. Retorne apenas os campos necessários à tarefa; masque telefone/e-mail quando o valor completo não for indispensável.
3. Não exporte nem despeje contatos em massa. Para contagens, use `limit: 1` e leia `pagination.total`.
4. Para aplicar tags, chame `crm_list_tags` antes e reutilize a grafia existente.
5. Execute `crm_add_tags`.
6. Verifique com `crm_get_contact` e resuma sem repetir PII desnecessária.

### Negócio/card

1. Releia `crm_list_pipelines` e obtenha `pipeline_id`/`stage_id` atuais.
2. Localize o card com `crm_list_deals`; pagine se necessário.
3. Execute `crm_create_deal` ou `crm_move_deal_stage`.
4. Verifique com nova listagem filtrada por pipeline/etapa e busca.

Nunca use um `stage_id` guardado na referência sem confirmar que ele ainda pertence ao pipeline atual.

### Funil e estágios

1. Entreviste o processo real: produto, ticket, ciclo, canais, equipe e pontos de decisão.
2. Desenhe o pipeline inteiro antes de criar; não há tool para adicionar estágio isolado posteriormente.
3. Defina três dimensões independentes:
   - `category`: `captacao`, `qualificacao`, `conversao` ou `null`;
   - `conversion_type`: `qualified`, `proposal`, `won`, `lost` ou `null`;
   - `compute_value`: se o valor do card entra no total.
4. Mostre o diff e obtenha aprovação quando estiver propondo uma nova estrutura.
5. Execute e verifique.

Gotchas:

- O primeiro estágio de `crm_create_pipeline` vira o ponto de entrada.
- `crm_create_pipeline` sem `stages` cria o template padrão de cinco etapas.
- Um pipeline operacional não deve receber categorias de venda artificiais.
- `crm_update_pipeline action=archive` não arquiva o padrão nem o último pipeline ativo.

Playbooks por nicho: `reference/playbooks-por-nicho.md`.

### Automações

1. Leia `reference/automacoes.md` e valide gatilho, steps e edges.
2. `automation_create_workflow` cria somente **rascunho**.
3. Um humano publica a versão no painel.
4. Só depois `automation_set_status` pode ativar.
5. Ativar workflow capaz de enviar mensagem a terceiros exige confirmação específica.

`automation_get_workflow` lê a definição publicada; um rascunho pode aparecer sem nodes/edges. Não declare que o rascunho está vazio sem considerar essa limitação.

### Agente de IA

1. Leia `agent_get_config` e `agent_list_tools`.
2. Antes de alterar prompt, preserve o hash anterior e apresente um diff resumido. Se rollback exigir o texto completo, mantenha-o apenas em memória/sessão privada, nunca no repositório ou em logs.
3. `agent_update_prompt` substitui o prompt inteiro.
4. `agent_set_followups` substitui toda a sequência; `steps: []` apaga tudo e não liga o interruptor mestre.
5. `agent_update_settings enabled_whatsapp=true` coloca o agente em contato com terceiros: confirme antes.
6. Para `agent_import_tools`/`agent_update_tool`, confirme após o diff sempre que a tool puder alterar CRM, atribuir atendente, comunicar terceiros, enviar mídia/catálogo, criar lembrete ou operar calendário.
7. Após qualquer escrita, releia configuração/tools e compare com o solicitado.

Detalhes: `reference/prompt-do-agente.md`.

## Verificação pós-escrita

Toda escrita termina com uma evidência verificável:

- tag: `crm_get_contact` mostra a tag;
- card: `crm_list_deals` mostra etapa/status esperado;
- pipeline: `crm_list_pipelines` mostra nome, ordem e `category`;
- etapa: preserve a resposta de `crm_update_stage`; a listagem não mostra todos os campos;
- workflow: listagem mostra nome/status; definição de rascunho pode não aparecer;
- agente: `agent_get_config`/`agent_list_tools` refletem a mudança.

Se a tool de leitura não expõe todos os campos alterados, declare **verificação parcial** e cite os campos confirmados pela resposta da escrita. Nunca invente uma releitura que o MCP não fornece.

## Regras de domínio importantes

- `crm_add_tags` é aditivo e idempotente; não remove tags.
- Tags não têm cadastro isolado: surgem quando aplicadas a um contato existente.
- Automações não criam cards. A tool `move_kanban` do agente pode criar um card com valor zero ao mover um contato sem deal.
- Nós determinísticos de automação não são o agente de IA.
- “Mia” nas descrições é rótulo legado; use “agente de IA”.
- Mensagens de automação para WhatsApp devem respeitar janela de sessão e templates aprovados. Fora da janela, use `delivery_mode=template`/`auto` com template válido.

## Erros comuns

- `org_not_allowed`: rode `list_organizations` e use o ID exato.
- `insufficient_role`: escrita estrutural exige owner/manager.
- `org_billing_blocked`: cobrança bloqueia escritas de CRM.
- `not_found` no agente: ele ainda não foi configurado uma vez no painel.
- `plan_limit`: limite de pipelines atingido.
- `validation_error` ao ativar workflow: falta versão publicada.
- `allowed_types=[]`: plano sem tools de IA.
- Campo extra: todos os inputs são estritos; remova argumentos não documentados.

## Referências

- `reference/organizacao-nexo-org2.md` — resolução segura do alvo e inventário efêmero.
- `reference/catalogo-tools.md` — 29 tools, schemas, papéis e erros.
- `reference/automacoes.md` — gatilhos, nós, edges e ciclo rascunho/publicação.
- `reference/prompt-do-agente.md` — prompt, ajustes, follow-ups e tools.
- `reference/playbooks-por-nicho.md` — entrevista e modelos de funil.

## Checklist de conclusão

- [ ] `list_organizations` confirmou o alvo autorizado ao vivo.
- [ ] IDs foram relidos antes da escrita.
- [ ] A ação respeitou o nível de confirmação.
- [ ] Nenhum token apareceu em resposta, arquivo versionado ou log.
- [ ] PII foi minimizada e nenhuma base de contatos foi despejada.
- [ ] A resposta da escrita foi preservada.
- [ ] O estado foi relido ou a verificação parcial foi declarada.
- [ ] O relatório informa sistema de origem: CRPro MCP.
