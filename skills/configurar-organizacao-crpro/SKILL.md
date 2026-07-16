---
name: configurar-organizacao-crpro
description: Use quando alguém quiser configurar, montar ou organizar uma organização no CRPro (crpro.com.br) pelo MCP do CRPro (servidor `crpro`, endpoint /api/mcp) — criar funil/pipeline e estágios do Kanban, definir pilares de jornada e marcos de conversão, etiquetas/tags, automações/workflows, ou configurar o agente de IA (prompt, ajustes, follow-ups, tools). Termos-gatilho: onboarding de cliente, montar CRM, criar funil, configurar estágio, configurar automação, configurar agente de IA.
---

# Configurar uma organização no CRPro (via MCP)

## Visão geral

O **CRPro** (crpro.com.br) é um CRM de WhatsApp. O servidor **MCP `crpro`** te dá 25 ferramentas para configurar uma organização **real, em produção**: funil (Kanban), etiquetas, automações e o agente de IA.

**Princípio central — toda escrita é ao vivo, numa organização de produção.** Não existe sandbox. Cada `crm_create_pipeline`, `crm_update_stage`, `automation_create_workflow` etc. altera o CRM que o cliente usa com clientes reais. Portanto o método é sempre: **entender o negócio → propor a estrutura → confirmar com a pessoa → executar → reler e mostrar.** Nunca invente um funil sem entender o nicho.

## Quando usar

- A pessoa quer montar/organizar o CRM: criar funil, estágios, pilares, marcos, etiquetas, automações, ou configurar o agente de IA.
- Onboarding de uma organização nova, ou reorganização de uma existente.

**Quando NÃO usar (não existe no MCP):** enviar mensagem no WhatsApp, criar conta/organização, mexer em cobrança/assinatura, criar funil de nutrição ou formulário, publicar automação. Essas ações são feitas por humano no painel — ou simplesmente não existem. Se precisar de uma delas, diga isso claramente em vez de tentar contornar.

## Conexão e pré-requisitos (cheque ANTES de configurar)

1. **Servidor** `crpro` → `https://crpro.com.br/api/mcp`, header `Authorization: Bearer <token mcp_...>`. O token é gerado pelo cliente em **Configurações → Conta → "Conecte sua IA"**.
   - <!-- TEMPORÁRIO: remover quando o MCP estiver na produção --> Enquanto o MCP ainda não está no ar na produção, use o ambiente de teste: `https://prototipodev.crpro.com.br/api/mcp` (token gerado no painel do próprio prototipodev). Mesmo formato, mesmas tools.
2. **Escopos do token** limitam o que você consegue fazer. Se faltar um escopo, a tool nem aparece. Escopos: `crm:read`, `crm:write`, `reports:read`, `automations:read`, `automations:write`, `agent:read`, `agent:write`. (`orgs:read` é implícito — todo token tem.)
3. **Papel na organização.** Toda escrita estrutural (pipeline, estágio, automação, agente) exige **owner** ou **manager**. Se vier `insufficient_role`, o token pertence a alguém sem permissão — peça um token de dono/gerente. Leitura e `crm_create_deal`/`crm_move_deal_stage`/`crm_add_tags` valem para qualquer papel.
4. **`organization` em toda chamada.** Comece **sempre** por `list_organizations`, pegue o `id` (ou slug) da org certa e passe-o no campo `organization` de **todas** as chamadas seguintes. Se o token não tiver acesso àquela org, o erro é `org_not_allowed` (o mesmo erro para "não existe" e "é de outro dono" — não é bug, é anti-vazamento).
5. **Agente de IA exige plano com IA** e **configuração inicial pelo painel.** As tools `agent_*` de escrita só funcionam se o agente já foi ligado uma vez em **Automação → Agente**; senão retornam `not_found` ("agente ainda não configurado"). Sem plano de IA, as tools de tipo de ferramenta ficam bloqueadas (`allowed_types` vazio).

## Fluxo de configuração (ordem recomendada)

> Nas etapas 2, 5, 6 e 7 você toma decisões que moldam o CRM. **Proponha e confirme antes de escrever.**

| # | Etapa | Tools | Nota |
|---|-------|-------|------|
| 0 | Conectar e escolher a org | `list_organizations` | Guarde o `organization` para todas as chamadas. |
| 1 | **Entrevistar o negócio** | — | Nicho, o que vende, ticket, ciclo de venda, etapas reais, canais, equipe, se usa IA. Perguntas em `reference/playbooks-por-nicho.md`. |
| 2 | **Desenhar e criar o funil** | `crm_create_pipeline` | Traduza o processo de venda em estágios ordenados. Já mande `stages` com pilar/marco/valor quando souber. |
| 3 | **Refinar os estágios** | `crm_list_pipelines` → `crm_update_stage` | Marco de conversão, somar valor, ponto de entrada, cor, vincular funil de nutrição. |
| 4 | **Gerenciar pipelines** (se houver +1) | `crm_update_pipeline` | Renomear, arquivar, definir padrão. |
| 5 | **Etiquetas (tags)** | `crm_list_tags`, `crm_add_tags` | Defina a taxonomia e **sugira quando aplicar cada etiqueta**. |
| 6 | **Automações** | `automation_create_workflow` → (humano publica) → `automation_set_status` | Nascem como **rascunho**. Ver `reference/automacoes.md`. |
| 7 | **Agente de IA** (se o plano tiver) | `agent_update_settings`, `agent_update_prompt`, `agent_set_followups`, `agent_import_tools` | Ver `reference/prompt-do-agente.md`. |
| 8 | **Verificar** | `crm_list_pipelines`, `agent_get_config`, `automation_list_workflows`… | Releia o que criou e mostre à pessoa. |

Esquema completo de cada tool (campos, tipos, limites, erros): **`reference/catalogo-tools.md`**.

## As três dimensões de um estágio (o que perguntar)

Ao desenhar o funil, cada estágio tem três configurações independentes que a pessoa **não vai citar sozinha** — você precisa perguntar:

| Dimensão | Campo | Valores | O que é / quando usar |
|----------|-------|---------|------------------------|
| **Pilar da jornada** | `category` | `captacao` \| `qualificacao` \| `conversao` \| `null` | Classifica o estágio no dashboard de 3 pilares. Ex.: "Novo lead" = `captacao`; "Qualificado" = `qualificacao`; "Fechado" = `conversao`. |
| **Marco de conversão** | `conversion_type` | `qualified` \| `proposal` \| `won` \| `lost` \| `null` | Marca o estágio como um evento-chave do funil (lead qualificado, proposta enviada, ganho, perdido). Alimenta métricas de conversão. `null` = etapa neutra. |
| **Somar valor** | `compute_value` | `true` \| `false` | Se `true`, o valor (R$) dos negócios nesse estágio entra no total do pipeline. Use em estágios "com dinheiro na mesa" (Proposta, Negociação, Fechado). |

**Perguntas obrigatórias antes de finalizar os estágios:**
1. Algum estágio precisa **somar o valor** dos negócios no total do pipeline? (→ `compute_value`)
2. Algum estágio é um **marco** — lead qualificado, proposta enviada, ganho ou perdido? (→ `conversion_type`)
3. Algum estágio deve **disparar automação** (→ criar workflow com gatilho `mudou_de_etapa`) ou **vincular um funil de nutrição** já existente (→ `nutrition_funnel_id` em `crm_update_stage`)?

E o **ponto de entrada**: exatamente um estágio por pipeline é onde novos leads caem (`is_default_entry_point`). Ao criar via `crm_create_pipeline`, o **primeiro** estágio da lista vira o ponto de entrada automaticamente.

**Funil não-vendas (operacional/fulfillment):** `category` e `conversion_type` existem para o funil de **vendas** e para o dashboard de 3 pilares. Se o funil for operacional (pedidos, suporte, produção, entrega), **deixe `category`/`conversion_type` como `null`** onde não houver um marco de venda de verdade — não force `proposal`/`qualificacao` num estágio que é só uma fase de operação. Use `compute_value` só se fizer sentido somar R$.

## Regras de ouro (gotchas que quebram a configuração)

- **`crm_create_pipeline` sem `stages`** = cria o template padrão de 5 etapas (Lead, Contato, Qualificação, Proposta, Fechado). **Com `stages`** = usa exatamente as suas (1 a 15). Não dá pra "adicionar" um estágio depois via tool — só criar o pipeline inteiro de novo ou editar os existentes com `crm_update_stage`. Planeje os estágios antes de criar.
- **Ponto de entrada é único.** Setar `is_default_entry_point: true` num estágio desliga o dos outros do mesmo pipeline automaticamente.
- **`crm_add_tags` é ADITIVO e idempotente.** Nunca remove tags; reenviar a mesma tag (mesmo com espaços/maiúsculas diferentes) não duplica. **Não existe** tool para criar etiqueta no catálogo isoladamente nem para remover tag — a tag "nasce" ao ser aplicada a um contato. **Numa org zerada (sem contatos), não dá para pré-provisionar a taxonomia** (`crm_add_tags` num telefone inexistente → `not_found`): documente as etiquetas planejadas para o cliente e aplique-as conforme os contatos chegam.
- **Cards (deals) quase nunca nascem sozinhos.** `crm_create_deal` (você) e o painel criam cards. Automações **não** criam. A **única** criação automática a partir da conversa é a tool `move_kanban` do **agente de IA**: ao mover um contato sem deal, ela cria um (`value: 0`). Se o cliente precisa de "1 card por pedido/lead" automático e não vai usar o agente, avise que isso não está no escopo do MCP.
- **Automações nascem `draft`.** `automation_create_workflow` **nunca** publica nem ativa. Um humano precisa **publicar pelo painel** (Configurações → Automações); só depois `automation_set_status` consegue ativar (senão `validation_error`: "publique antes"). Avise a pessoa desse passo manual.
- **Interpretar resposta em automação é determinístico, não IA.** Os nós de resposta (`interpretar_resposta`: `numero_faixa`/`sim_nao`/`contem`/`qualquer`) usam palavra-chave/faixa — não o agente de IA. Não misture as duas coisas.
- **Agente de IA: `agent_set_followups` SUBSTITUI tudo** (não é aditivo) e **não liga o follow-up** — o interruptor é `ai_followup_enabled` em `agent_update_settings`. Mandar `steps: []` apaga todos os follow-ups.
- **`agent_delete_tool` exige `confirm: true`** literal. É irreversível.
- **`agent_update_prompt`/`agent_update_settings` não criam o agente** — exigem que ele já exista (configurado uma vez no painel).
- **"Mia" nas descrições das tools é rótulo legado** da funcionalidade de agente de IA. O agente de cada organização tem o nome que o cliente quiser — refira-se a ele como "o agente de IA", não "Mia".

## Erros comuns

| Erro (code) | Causa | O que fazer |
|-------------|-------|-------------|
| `org_not_allowed` | Org não está no token, ou você mandou o slug errado | Rode `list_organizations` e use o `id` exato. |
| `insufficient_role` | Token não é de owner/manager | Peça um token de dono/gerente para escritas estruturais. |
| `not_found` (agente) | Agente de IA nunca configurado no painel | Peça pra ligar o agente uma vez em Automação → Agente. |
| `plan_limit` | Limite de pipelines do plano atingido | Não dá pra criar mais; arquive um (`crm_update_pipeline` archive) ou avise. |
| `validation_error` ao ativar automação | Automação só tem rascunho | Humano publica pelo painel, depois `automation_set_status`. |
| `allowed_types` vazio em `agent_list_tools` | Plano sem IA / sem tools | Não importe tools do agente; confirme o plano. |

## Referências (leia conforme a etapa)

- **`reference/catalogo-tools.md`** — as 24 tools com escopo, papel exigido, input schema (campos, tipos, limites) e códigos de erro. É a fonte da verdade dos argumentos.
- **`reference/automacoes.md`** — gatilhos, tipos de nó/passo, `edges`, o ciclo rascunho→publicar→ativar, e um exemplo completo de workflow JSON.
- **`reference/prompt-do-agente.md`** — como escrever o `system_prompt` alinhado ao CRPro, referência de todos os ajustes de `agent_update_settings`, follow-ups e tools do agente.
- **`reference/playbooks-por-nicho.md`** — roteiro de entrevista + 4 nichos (estética/clínica, agência, infoproduto/mentoria, imobiliária) mapeados em funil completo (estágios + pilar + marco + valor), etiquetas e automações sugeridas.
