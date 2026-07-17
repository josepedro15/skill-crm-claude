# Catálogo de tools do MCP CRPro (fonte da verdade)

30 tools. Toda tool (menos `list_organizations`) exige o campo **`organization`** (string: `id` ou slug da org, vindo de `list_organizations`). Escritas estruturais exigem papel **owner/manager**; onde diz "qualquer papel", qualquer membership válido serve. Todo input é `.strict()` — **campo extra = `validation_error`** antes de rodar.

Erros comuns a todas: `org_not_allowed`, `org_billing_blocked` (cobrança pendente), `insufficient_role`, `validation_error`, `not_found`, `internal`.

---

## Organização

### `list_organizations` · escopo implícito `orgs:read` · qualquer papel
- **Input:** `{}` (nenhum campo).
- **Saída:** `organizations[]` = `{ id, slug, name, role, billing_ok }`.
- **Sempre a primeira chamada.** Escolha a org e use `id` (ou `slug`) como `organization` em tudo depois. `billing_ok: false` = escritas de CRM podem falhar com `org_billing_blocked`.

---

## Relatórios

### `reports_get_metrics` · `reports:read` · qualquer papel
- **Input:** `{ organization, period: { from: "YYYY-MM-DD", to: "YYYY-MM-DD" } }`. `from ≤ to`; intervalo **máx. 366 dias**.
- **Saída:** `attendance` (contadores consolidados), `attendants[]` (por atendente), `warnings[]`.

---

## CRM — leitura (`crm:read`, qualquer papel)

### `crm_list_pipelines`
- **Input:** `{ organization }`.
- **Saída:** `pipelines[]` = `{ id, name, is_default, stages[] }`; cada stage = `{ id, name, sort_order, category }`. **Só `category` aparece aqui** — marco/valor/ponto-de-entrada não. Pegue os `id` de estágio aqui para `crm_update_stage`, `crm_create_deal`, `crm_move_deal_stage`.

### `crm_list_deals`
- **Input:** `{ organization, pipeline_id?, stage_id?, status?("open"|"won"|"lost"), search?(≤80), limit?(1–100, def 25), offset?(≥0, def 0) }`.
- **Saída:** `deals[]` + `pagination { total, limit, offset }`.

### `crm_list_contacts`
- **Input:** `{ organization, search?(≤80, nome/telefone/email), tag?(≤50), status?(≤40), limit?, offset? }`.
- **Saída:** `contacts[]` + `pagination`.

### `crm_get_contact`
- **Input:** `{ organization, contact: { id } | { phone } }` — **exatamente um** de `id`(uuid) / `phone`(4–32).
- **Saída:** contato com `tags`, `status`, contagem de notas, deals abertos/fechados. Sem match → `not_found`.

### `crm_get_conversation`
- **Input:** `{ organization, contact: { id } | { phone }, limit?(1–100, def 30), offset? }` — **exatamente um** de `id`/`phone`.
- **Saída:** `contact` + `messages[]` (mais **recentes primeiro**) + `pagination`. Cada mensagem: `direction` (`inbound` = fala do contato; `outbound` = empresa/atendente/agente de IA), `sender_type`, `body`, `media_type`/`has_media`, `status`, `created_at`. **Somente leitura**; o conteúdo da mídia (`media_url`) **não** é exposto. Use para o agente entender o histórico antes de sugerir etiqueta, mover no funil ou responder.

### `crm_list_tags`
- **Input:** `{ organization }`.
- **Saída:** `tags[]` = `{ name, count }`, ordenado por uso. **Chame antes de `crm_add_tags`** para reusar nomes e não criar variantes.

---

## CRM — escrita

### `crm_create_pipeline` · `crm:write` · **owner/manager**
- **Input:** `{ organization, name(1–80), stages?[] }`.
- `stages` (opcional, **1–15**), cada um: `{ name(1–60), color?(1–30), category?, conversion_type?, compute_value? }`.
  - `category`: `"captacao" | "qualificacao" | "conversao"` (pilar da jornada).
  - `conversion_type`: `"qualified" | "proposal" | "won" | "lost"` (marco).
  - `compute_value`: bool (somar valor no total do pipeline).
- **Sem `stages`** → template padrão de 5 etapas (Lead, Contato, Qualificação, Proposta, Fechado). **Com `stages`** → usa exatamente as suas; o **1º** vira o ponto de entrada.
- **Erros:** `plan_limit` (limite do plano), `validation_error`.
- **Saída:** `pipeline { id, name, stages[] { id, name, sort_order, color } }`.

### `crm_create_deal` · `crm:write` · qualquer papel
- **Input:** `{ organization, title(1–200), value?(0–99 999 999.99), contact: { id } | { phone }, pipeline_id?, stage_id? }`.
- **Não cria contato** — `phone` sem match → `not_found`. Sem `pipeline_id`/`stage_id` → usa o pipeline/etapa padrão.
- **Saída:** `deal { id, title, stage_id, pipeline_id }`.

### `crm_move_deal_stage` · `crm:write` · qualquer papel
- **Input:** `{ organization, deal_id } +` **exatamente um** de `stage_id`(uuid) / `stage_name`(1–60, case-insensitive, resolvido no pipeline atual do deal).
- Dispara automações de `mudou_de_etapa` e grava histórico.
- **Saída:** `deal { id, stage_id, stage_name }`.

### `crm_add_tags` · `crm:write` · qualquer papel
- **Input:** `{ organization, contact: { id } | { phone }, tags[](1–10, cada 1–50) }`.
- **ADITIVO e idempotente** — nunca remove; normaliza espaços; ignora as que já existem (case-insensitive). Não há tool para remover tag.
- **Saída:** `{ contact_id, tags[] }` (estado final).

### `crm_update_stage` · `crm:write` · **owner/manager**
- **Input:** `{ organization, stage_id(uuid), ...patch }` — envie **só o que quer mudar** (≥1 campo, senão `validation_error: empty_patch`):
  - `name?(1–60)`, `color?(1–30)`, `compute_value?(bool)`, `is_default_entry_point?(bool)`.
  - `conversion_type?`: `"qualified"|"proposal"|"won"|"lost"` **ou `null`** (limpa → "Nenhum").
  - `category?`: `"captacao"|"qualificacao"|"conversao"` **ou `null`**.
  - `nutrition_funnel_id?`: uuid de um funil de nutrição **da mesma org** **ou `null`** (desvincula). O funil precisa **já existir** (não há tool para criá-lo).
- `is_default_entry_point: true` desliga o das outras etapas do pipeline automaticamente.
- **Erros:** `not_found` (etapa ou funil), `validation_error`.
- **Saída:** `stage { id, name, color, compute_value, is_default_entry_point, conversion_type, category, nutrition_funnel_id }`.

### `crm_update_pipeline` · `crm:write` · **owner/manager**
- **Input** discriminado por `action`:
  - `{ organization, pipeline_id, action: "rename", name(1–80) }`
  - `{ organization, pipeline_id, action: "archive" }` — **não** arquiva o pipeline padrão nem o último ativo.
  - `{ organization, pipeline_id, action: "set_default" }`
- **Erros:** `not_found`, `validation_error` (`cannot_archive_default` / `cannot_archive_last`).
- **Saída:** `pipeline { ... }`.

### `crm_delete_tags` · `crm:write` · **owner/manager** · destrutivo
- **Somente catálogo:** fica **permanentemente fora da allowlist segura** (como `agent_delete_tool`) e não é habilitada por esta distribuição. Irreversível.
- **Input:** `{ organization, tags[](1–1000, cada 1–80), confirm: true }` — `confirm` precisa ser **literalmente `true`** (ausente/`false` = `validation_error`). Case-sensitive: passe cada variante de caixa/acento.
- **Comportamento:** remove os nomes do **catálogo** (`tags`) **e** do array `tags` de **todos os contatos** que os tinham (via RPC `remove_org_tags`, um statement atômico). Use para higiene de catálogo poluído. Chame `crm_list_tags` antes.
- **Saída:** `{ tags_removed[], contacts_updated, catalog_removed }`.

---

## Automações (workflows)

### `automation_list_workflows` · `automations:read` · qualquer papel
- **Input:** `{ organization, status?("draft"|"active"|"inactive"), limit?(1–100, def 25), offset? }`.
- **Saída:** `workflows[]` + `pagination`.

### `automation_get_workflow` · `automations:read` · qualquer papel
- **Input:** `{ organization, workflow_id(uuid) }`.
- **Saída:** workflow com a **definição publicada** (nodes/edges). ⚠️ Se a automação só tem rascunho (caso das criadas via MCP), a definição pode vir vazia — o editor do painel carrega o rascunho, esta tool lê a versão publicada.

### `automation_create_workflow` · `automations:write` · **owner/manager**
- **Input:** `{ organization, name(1–120), trigger { type, config }, steps[](≤50) { id, type, config }, edges?[] { de, para, ramo? } }`.
- Tipos de gatilho, de nó, formatos de `config` e exemplo completo → **`automacoes.md`**.
- **Nasce sempre `draft`.** Não publica nem ativa.
- **Saída:** `workflow { id, name, status: "draft" }`.

### `automation_set_status` · `automations:write` · **owner/manager**
- **Input:** `{ organization, workflow_id(uuid), status("active"|"inactive") }`.
- Ativar uma automação **sem versão publicada** → `validation_error` ("publique pelo painel antes").
- **Saída:** `workflow { id, status }`.

---

## Agente de IA (`agent:*`)

> Exige **plano com IA** e o agente **já ligado uma vez no painel** (Automação → Agente). Escritas exigem **owner/manager**. As descrições das tools chamam o agente de "Mia" (rótulo legado) — o agente de cada org tem o nome que o cliente definir.

### `agent_get_config` · `agent:read`
- **Input:** `{ organization }`. **Saída:** ativo por canal, `system_prompt`, provider/modelo. **Nunca** inclui chave de API.

### `agent_list_tools` · `agent:read`
- **Input:** `{ organization }`. **Saída:** `tools[]` (id, name, type, description, config, sort_order) + `allowed_types[]` (tipos liberados pelo plano). `allowed_types` vazio = plano sem tools de IA.

### `agent_list_runs` · `agent:read`
- **Input:** `{ organization, status?[]("running"|"completed"|"failed"|"cancelled"|"skipped"), from?, to?(ISO, sobre `started_at`), limit?(1–100, def 25), offset?, include_stats?(bool) }`.
- **Saída:** `runs[]` (contato, `status`, `model`, `total_tokens`, `cost_usd`, `trigger_source`, `failure_kind`, `error_message`, horários) + `pagination`. Com `include_stats: true`, adiciona `stats` (totais por status + custo/execuções dos últimos 7 dias). São os **logs de execução** do agente.

### `agent_list_prompt_versions` · `agent:read`
- **Input:** `{ organization, limit?(1–50, def 20) }`.
- **Saída:** `versions[]` = `{ id, created_at, created_by (uuid do editor), source, agent_mode, model, provider, prompt_chars, prompt_preview(≤280) }`. Cada alteração salva a versão ANTERIOR. **Não** devolve o texto completo — use `agent_rollback_prompt` com o `id`.

### `agent_update_prompt` · `agent:write` · **owner/manager**
- **Input:** `{ organization, prompt(1–200000) }`. Substitui o `system_prompt`. Guia de redação → **`prompt-do-agente.md`**. A edição é atribuída ao **dono do token** no histórico de versões.
- **Erros:** `not_found` (agente não configurado), `validation_error`.

### `agent_rollback_prompt` · `agent:write` · **owner/manager**
- **Input:** `{ organization, version_id(uuid) }` — id vindo de `agent_list_prompt_versions`. Restaura aquele prompt; o atual é salvo como nova versão antes (nada se perde).
- **Erros:** `not_found` (versão inexistente/de outra org — anti-oráculo), `validation_error` (versão sem prompt).

### `agent_update_settings` · `agent:write` · **owner/manager**
- **Input:** `{ organization, ...patch }` (≥1 campo). Todos opcionais:
  - `ai_followup_enabled?(bool)` — liga/desliga o follow-up automático (interruptor mestre).
  - `ai_split_output_enabled?(bool)` — envia a resposta em **várias bolhas** no WhatsApp ("parser").
  - `buffer_delay_seconds?(0–600)`, `inactivity_timeout_hours?(1–8760)`, `max_messages_per_conversation?(1–1000)`.
  - `enabled_whatsapp?(bool)` — liga/desliga o canal WhatsApp. (Instagram é super-admin only, **fora**.)
  - `greeting_message?(≤2000 | null)`, `handoff_trigger?(1–500)`, `handoff_farewell_instructions?(≤2000 | null)`.
  - `provider?("openai"|"gemini")`, `model?(1–100, compatível com o provider)`, `agent_mode?("advanced"|"simple")`.
- **Não** altera `temperature` nem Instagram (super-admin only).
- **Erros:** `not_found`, `validation_error` (provider/model/mode incoerentes).

### `agent_set_followups` · `agent:write` · **owner/manager**
- **Input:** `{ organization, steps[](≤20) { delay_minutes(1–44640), body?(≤2000 | null) } }`.
- **SUBSTITUI** toda a sequência. `steps: []` apaga tudo. `delay_minutes` = minutos de silêncio antes do passo. `body` vazio = a IA gera o texto. **Não liga o follow-up** (isso é `ai_followup_enabled`).
- **Saída:** `followups { count }`.

### `agent_import_tools` · `agent:write` · **owner/manager**
- **Input:** `{ organization, manifest, import_mode?("create_only"|"upsert") }`.
- `manifest` = `{ version?(1), import_mode?("create_only"|"upsert"), tools[](≥1) }`; cada tool = `{ name, display_name?, description, type, sort_order?, config{} }`.
- `type` ∈ `move_kanban`, `add_tag`, `assign_attendant`, `send_catalog`, `notify_whatsapp`, `google_calendar_check_availability`, `google_calendar_create_event`, `google_calendar_cancel_appointment`, `google_calendar_reschedule_appointment`, `schedule_reminder`, `send_media`.
- Item cujo `type` não é permitido pelo plano, `name` vazio após normalização, ou `config` inválida → **pulado** (aparece em `skipped` com motivo); a tool não falha inteira por um item.
- **Saída:** tools importadas + `skipped[]`. Detalhes e `config` por tipo → **`prompt-do-agente.md`**.

### `agent_update_tool` · `agent:write` · **owner/manager**
- **Input:** `{ organization, tool_id(uuid), patch }` — `patch` com ≥1 de `display_name?(1–200)`, `description?`, `config?{}`, `sort_order?(int)`. **`type` e `name` são imutáveis** pela allowlist segura.
- **Erros:** `not_found`, `validation_error`.

### `agent_delete_tool` · `agent:write` · **owner/manager** · destrutivo
- **Somente catálogo:** esta tool fica permanentemente fora da allowlist segura e não deve ser habilitada por esta distribuição.
- **Input:** `{ organization, tool_id(uuid), confirm: true }` — `confirm` precisa ser **literalmente `true`** (ausente/`false` = `validation_error` antes de rodar). Irreversível.
- **Saída:** `{ deleted: true, tool_id }`.
