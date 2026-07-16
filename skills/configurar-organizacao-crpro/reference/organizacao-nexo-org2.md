# Organização Nexo org2 — resolução operacional segura

Este arquivo não contém UUIDs, slugs, contagens, contatos, tags, configuração do agente ou outros snapshots internos. O repositório é público; o estado operacional deve ser obtido ao vivo pelo MCP e mantido apenas na sessão de trabalho.

## Identidade autorizada

- **Nome esperado:** Nexo org2
- **Autorização:** determine ao vivo pelo papel devolvido; não versione o estado atual.
- **Endpoint:** `https://prototipodev.crpro.com.br/api/mcp`

A primeira chamada de toda operação é `list_organizations`.

1. Localize uma única organização com nome exato `Nexo org2`.
2. Confirme que o papel devolvido permite a tool solicitada e que a cobrança não bloqueia a escrita.
3. Use o `id` devolvido nessa chamada durante a sessão; não persista o valor no repositório.
4. Se o nome não existir, aparecer duplicado, o papel divergir ou a cobrança estiver bloqueada, interrompa a escrita e reporte a divergência.

## Inventário ao vivo

Chame, em paralelo quando as consultas forem independentes:

- `reports_get_metrics` para o período solicitado;
- `crm_list_pipelines`;
- `crm_list_tags`;
- `automation_list_workflows`;
- `agent_get_config`;
- `agent_list_tools`.

Para contagens de contatos ou negócios, use `limit: 1, offset: 0` e leia `pagination.total`. Não despeje registros pessoais no relatório.

## Dados efêmeros

IDs de organização, pipelines, etapas, workflows, tools e contatos são dados vivos:

- releia-os imediatamente antes de qualquer escrita;
- mantenha-os somente na sessão/execução corrente;
- não os copie para commits, issues, PRs, logs públicos ou respostas desnecessárias;
- se um ID mudar ou desaparecer, reporte drift e interrompa a escrita relacionada.

## Revisão estrutural

Antes de alterar recursos:

- pipelines/etapas: leia a estrutura completa e confirme categorias e marcos;
- workflows: diferencie rascunho de versão publicada;
- agente de IA: releia configuração e tools, apresente diff e preserve rollback;
- qualquer dado de contato: aplique minimização de PII e limite/paginação.

O estado ao vivo do MCP sempre prevalece sobre qualquer anotação anterior.