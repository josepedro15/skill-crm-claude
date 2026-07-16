# Organização Nexo org2 — perfil operacional

> Snapshot confirmado pelo MCP em **16/07/2026**. IDs de recursos são voláteis: chame as tools de leitura antes de qualquer escrita. Este arquivo não substitui o estado ao vivo.

## Identidade autorizada

- **Nome:** Nexo org2
- **ID:** `d34e8872-178e-4b8f-833b-54306654a957`
- **Slug:** `nexo-org2-201`
- **Papel do token:** `owner`
- **Cobrança:** `billing_ok=true`
- **Endpoint instalado:** `https://prototipodev.crpro.com.br/api/mcp`

A primeira chamada de toda operação continua sendo `list_organizations`. Interrompa qualquer escrita se ID, papel ou cobrança divergirem.

## Funis observados

### Vendas Padrão — padrão

- Pipeline: `87333aac-3d4f-40bc-a92d-497924cb59d4`
- Lead: `ad95d86f-83f2-48d9-b1d9-a1ff2fecfeb1`
- Qualificado: `09ef3200-b5b7-49b5-be37-3b3d176a3e95`
- Reunião Agendada: `b3dbc01b-aef4-4d8f-9f39-5a794101b807`
- Re-Agendar: `1c956055-503d-423a-a2b4-d2a6b67e5a95`
- Proposta/Negociação: `61dc47ef-d755-4d45-8325-4737fd020940`
- Fechado: `0f99a244-e32c-406a-b018-65966c7308c4`
- Não Quis: `16d36575-f65b-4d7d-b4b1-4edcc37efeca`
- PERDIDO: `7d2809a1-915f-42e3-9d6a-7317feaf6b49`

### Funeraria

- Pipeline: `acb8677f-1672-473c-b10f-bf58313091f2`
- Lead: `6e5cb050-0578-48b9-a1f3-2b335cff0802`
- Contato: `df19385a-a4a2-4f8f-b3f6-31858fa62cb5`
- Qualificação: `5569fc6f-1cd3-4260-9117-ad113375628c`
- Proposta: `b34d3d70-a630-4ad5-923e-206673ba5c73`
- Fechado: `81229699-76f0-4764-9851-5974dd758aa2`

## Estado observado

- 201 contatos.
- 216 negócios/cards.
- Tags em uso: `palestra`, `lead_frio_feira_SUBSTITUIR_NOME_EVENTO`, `Em acompanhamento`, `lead_frio_nexo`.
- Dois workflows em rascunho chamados `Nova automação`.
- Agente de IA desativado; WhatsApp e Instagram desativados.
- Provider/modelo observado: OpenAI / `gpt-5.4`.
- Sete tools customizadas observadas no agente.

## Alertas que exigem revisão antes de editar

1. **Tool com stage possivelmente órfão.** A tool `mover_financeiro` referencia o estágio `e2e4b43c-5acd-4118-a87a-66d519948add`, que não apareceu na leitura atual do pipeline Vendas Padrão. Não altere nem confie nessa tool sem validar o recurso ao vivo.
2. **Placeholders de evento.** Existem nomes/tags com `SUBSTITUIR_NOME_EVENTO`. Trate-os como configuração incompleta, não como taxonomia definitiva.
3. **Workflows duplicados e genéricos.** Os dois rascunhos `Nova automação` precisam ser inspecionados no painel/versão publicada antes de renomear, ativar ou descartar.
4. **Funil Funeraria sem classificação.** Os estágios observados têm `category=null`. Não preencha categorias/marcos automaticamente: confirme se esse funil é comercial e qual jornada deve alimentar os dashboards.
5. **Prompt do agente é conteúdo vivo.** Sempre obtenha `agent_get_config` imediatamente antes de propor alteração. Não copie o prompt atual para o repositório.

## Rotina de inventário ao vivo

Chame, em paralelo quando possível:

- `reports_get_metrics` para o período pedido;
- `crm_list_pipelines`;
- `crm_list_tags`;
- `automation_list_workflows`;
- `agent_get_config`;
- `agent_list_tools`.

Para contagens de contatos/deals, use `limit: 1, offset: 0` e leia `pagination.total`; não despeje registros pessoais no relatório.

## Política para IDs deste arquivo

- IDs servem como orientação e detecção de drift.
- A resposta ao vivo do MCP prevalece.
- Se um ID desaparecer, reporte drift e pare a escrita relacionada.
- Atualize este snapshot somente após inventário completo e revisão humana das anomalias.
