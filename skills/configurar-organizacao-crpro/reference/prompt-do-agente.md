# Agente de IA do CRPro — prompt, ajustes, follow-ups e tools

> Pré-requisitos: **plano com IA** + agente **já ligado uma vez no painel** (Automação → Agente). Sem isso, as tools `agent_*` de escrita retornam `not_found`. As descrições das tools dizem "Mia" — é rótulo legado; o agente de cada org tem o nome que o cliente escolher. **Refira-se a ele como "o agente de IA".**

## Como o agente funciona no CRPro

- Atende no **WhatsApp** (e Instagram, se um super-admin ligar — fora do MCP). Responde automaticamente às conversas em que está ativo.
- Segue o **`system_prompt`** (personalidade, conhecimento do negócio, regras) e pode chamar **tools customizadas** (mover no kanban, aplicar etiqueta, avisar vendedor, agendar…) que você configura.
- Pode **enviar a resposta em várias bolhas** (`ai_split_output_enabled`), fazer **follow-up automático** quando o lead some (`ai_followup_enabled` + `agent_set_followups`), e **transferir para humano** (handoff) quando bate um gatilho.

## Provider e modelo

- **Padrão recomendado para clientes leigos: `provider: "openai"`.** É mais previsível no onboarding. Deixe **Gemini** para modo avançado / quem pede explicitamente.
- O **`model`** é validado contra o provider — um modelo incompatível dá `validation_error`. Não invente nomes de modelo: use o que o painel oferece, e confirme o atual com `agent_get_config`. Ajuste provider/model por `agent_update_settings`.

## Escrevendo o `system_prompt` (`agent_update_prompt`, 1–20000 chars)

Um bom prompt de agente CRPro tem, nesta ordem:

1. **Identidade e papel** — nome do agente, empresa, o que ela vende, para quem.
2. **Objetivo da conversa** — qualificar? agendar? tirar dúvida e passar pro vendedor? Deixe UM objetivo primário claro.
3. **Tom de voz** — como a marca fala (próximo, formal, direto). Português do Brasil, mensagens curtas de WhatsApp.
4. **Conhecimento do negócio** — produtos/planos/preços, diferenciais, perguntas frequentes, o que NÃO prometer.
5. **Regras de uso das tools** — quando mover no kanban, quando aplicar etiqueta, quando avisar vendedor, quando agendar. Seja explícito ("quando o lead disser que quer comprar, use a tool `mover_para_vendas`").
6. **Quando transferir para humano** (handoff) — casos fora do escopo, reclamação, pedido de humano.
7. **Limites** — não inventar preço/prazo, não dar desconto sem autorização, não falar de concorrente, etc.

**Template (adapte ao nicho):**

```
Você é a [NOME], atendente virtual da [EMPRESA], que [o que a empresa faz] para [público].
Seu objetivo é [objetivo primário: ex. qualificar o lead e agendar uma conversa com um consultor].

Tom: próximo, gentil e direto. Fale como no WhatsApp — mensagens curtas, em português do Brasil, no máximo 2 a 3 linhas por vez. Use no máximo 1 emoji quando fizer sentido.

Sobre a [EMPRESA]:
- [produto/plano 1 — o que é, para quem, faixa de preço se puder falar]
- [diferencial]
- [pergunta frequente + resposta]

Como conduzir:
1. Cumprimente e descubra o que a pessoa precisa.
2. Qualifique: [perguntas-chave do nicho].
3. Quando [condição], use a tool [nome_da_tool] para [ação].
4. Se o lead demonstrar intenção de compra, use [tool] e avise o vendedor.

Nunca: prometer preço/prazo que não estão aqui, dar desconto, falar mal de concorrente.
Transfira para um humano quando: a pessoa pedir, houver reclamação, ou a dúvida fugir do que você sabe.
```

Alinhe SEMPRE ao nicho (ver `playbooks-por-nicho.md`). Antes de escrever, confirme com o cliente: nome do agente, objetivo, tom, e a lista de produtos/preços que ele autoriza o agente a citar.

## Ajustes (`agent_update_settings` — patch parcial)

| Campo | Faixa | Recomendação inicial |
|-------|-------|----------------------|
| `enabled_whatsapp` | bool | `true` para ligar o agente no WhatsApp. |
| `provider` / `model` | openai\|gemini / string | `openai` para leigos. |
| `agent_mode` | advanced\|simple | `simple` para clientes leigos; `advanced` para quem quer controle fino. |
| `greeting_message` | ≤2000 (""=limpar) | Saudação curta; ou deixe o prompt cuidar disso. |
| `buffer_delay_seconds` | 0–600 | ~5–10s: agrupa mensagens "picadas" do lead antes de responder. |
| `ai_split_output_enabled` | bool | `true` deixa a resposta em várias bolhas (mais humano no WhatsApp). |
| `inactivity_timeout_hours` | 1–8760 | ex. 24–48h para encerrar conversa parada. |
| `max_messages_per_conversation` | 1–1000 | trava de segurança contra loop. |
| `handoff_trigger` | 1–500 | frase/condição que passa para humano. |
| `handoff_farewell_instructions` | ≤2000 ("") | o que o agente diz ao transferir. |
| `ai_followup_enabled` | bool | `true` só se você também definir os passos (abaixo). |

Não altera `temperature` nem Instagram (super-admin only). `handoff_trigger` é a **condição, em linguagem natural**, que faz o agente transferir para humano (ex.: "cliente pede reembolso ou quer falar com uma pessoa").

**Três "inatividades" diferentes — não confunda:**
- `inactivity_timeout_hours` (ajuste) = depois de X horas **sem mensagem**, o agente **encerra a conversa** atual.
- `ai_followup_enabled` + `agent_set_followups` = o lead **parou no meio** de uma conversa ativa → o agente manda toques de reengajamento (minutos/horas).
- Gatilho de automação `inativo` = um **cliente antigo sumiu** há dias → dispara um workflow de reativação. É a camada de automação, não do agente.

## Follow-ups (`agent_set_followups`)

Sequência de mensagens quando o lead **para de responder**. `agent_set_followups` **SUBSTITUI** toda a lista (não soma); `steps: []` apaga. E **não liga sozinho** — ligue `ai_followup_enabled: true` em `agent_update_settings`. Substituir a lista ou ligar follow-up muda mensagens enviadas a terceiros: apresente a sequência e confirme antes.

- `delay_minutes` (1–44640 = até 31 dias): minutos de **silêncio** após a última mensagem da IA antes de disparar aquele passo.
- `body` (≤2000, opcional): texto fixo. Vazio/omitido = a IA gera o texto no momento.

**Exemplo — 3 toques (2h, 1 dia, 3 dias):**
```json
{ "organization": "<id>", "steps": [
  { "delay_minutes": 120,  "body": "Oi! Vi que a gente parou por aqui 😊 Ainda quer que eu te ajude?" },
  { "delay_minutes": 1440, "body": "" },
  { "delay_minutes": 4320, "body": "Última passadinha por aqui — se quiser retomar é só me chamar!" }
]}
```
Depois: `agent_update_settings { organization, ai_followup_enabled: true }`.

## Tools do agente (`agent_import_tools`)

Dão "mãos" ao agente. Só entram tipos liberados pelo plano (`allowed_types` em `agent_list_tools`); item inválido é **pulado** (`skipped`), não derruba o lote. `name` é normalizado para slug (minúsculas, `_`). `type` e `name` são **imutáveis** pela allowlist segura; uma troca exige procedimento administrativo separado, fora desta skill.

**Manifesto:** `{ version?: 1, import_mode?: "create_only"|"upsert", tools: [{ name, display_name?, description, type, sort_order?, config }] }`.
A `description` é **crítica**: é o que o LLM lê para decidir quando chamar a tool. Escreva-a orientada à intenção do lead ("Use quando o cliente confirmar que quer comprar").

### `config` por tipo

| `type` | `config` |
|--------|----------|
| `move_kanban` | `{ pipeline_id, stage_id }` (UUIDs de `crm_list_pipelines`) — ou `{ pipeline_name, stage_name }` — ou `{ pipeline_name, ensure_stage: { name, color? } }` (cria a etapa se faltar). **Cria o card sozinho:** se o contato ainda não tiver deal, essa tool **cria um** (título "Negociação - {nome}", `value: 0`) e o move; se já tiver, move o existente. É o único caminho para um card **nascer a partir da conversa** — nem automação nem os outros tipos criam deal. O `value` nasce 0 (precisa ser preenchido depois, manualmente ou no painel). |
| `add_tag` | `{ tag }` (obrigatório). |
| `assign_attendant` | `{ user_id }` (uuid do atendente). |
| `notify_whatsapp` | `{ notify_phone }` (número válido que recebe o aviso — inclusive um número externo que não é usuário do CRM). |
| `send_catalog` | `{ catalog_id? }` — exige um catálogo do WhatsApp já integrado; o `catalog_id` **não é descoberto via MCP**. Para enviar um cardápio/PDF, prefira `send_media` com URL pública. |
| `send_media` | `{ media_type: "image"\|"video"\|"audio"\|"document", file_url: "https://…", file_name? }` (`file_url` público, http(s)). |
| `schedule_reminder` | `{ message_template (use {{nome}}, {{minutos}}, {{horario}}), default_minutes_before?, max_minutes_before?, fallback_template? }`. |
| `google_calendar_check_availability` / `_create_event` / `_reschedule_appointment` | `{ calendars: [{ calendar_id, summary?, attendant_user_id }], workdays: [1,2,3,4,5], work_start?, work_end? }`. |
| `google_calendar_cancel_appointment` | `{ send_cancellation_updates?: "all"\|"externalOnly"\|"none" }`. |

> As tools de Google Calendar exigem calendários já integrados e `attendant_user_id` reais. Para a forma exata numa org que já usa, leia um exemplo com `agent_list_tools`. Só ofereça agendamento se o cliente pedir e tiver a integração.

### Exemplo de manifesto (2 tools)

```json
{
  "version": 1,
  "import_mode": "create_only",
  "tools": [
    { "name": "mover_para_vendas", "display_name": "Mover para Vendas",
      "type": "move_kanban",
      "description": "Use quando o lead confirmar interesse real de compra. Move o card para a etapa de Vendas.",
      "config": { "pipeline_name": "Comercial", "stage_name": "Em negociação" } },
    { "name": "avisar_time", "display_name": "Avisar o time",
      "type": "notify_whatsapp",
      "description": "Use quando o lead pedir para falar com um humano agora.",
      "config": { "notify_phone": "<E164_DESTINO>" } }
  ]
}
```

## Gotchas do agente

- `agent_update_prompt`/`agent_update_settings`/`agent_set_followups` **não criam** o agente — exigem que ele já exista (painel).
- `agent_set_followups` substitui tudo; e **não liga** o follow-up.
- `agent_import_tools` pula itens fora do plano (veja `skipped`); confira `allowed_types` antes.
- Antes de importar/atualizar tools, releia `agent_list_tools`, mostre o diff completo e confirme qualquer efeito em CRM, atribuição, comunicação, mídia, lembretes ou calendário.
- `agent_delete_tool` é irreversível e fica permanentemente fora da allowlist desta distribuição; não a habilite como atalho.
