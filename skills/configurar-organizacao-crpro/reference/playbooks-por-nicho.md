# Playbooks por nicho — entrevistar e traduzir em funil

O funil tem que espelhar o **processo comercial real** do cliente, não um modelo genérico. Entreviste primeiro, proponha depois, confirme antes de criar.

## Roteiro de entrevista (faça antes de configurar)

> **WhatsApp e reengajamento:** qualquer automação sugerida para horas/dias depois deve respeitar a janela de atendimento. Fora da janela, planeje um template aprovado e `delivery_mode: "template"`/`"auto"`; não prometa texto livre por sessão.

1. **O que você vende, exatamente?** Produto/serviço, ticket médio, é venda rápida ou ciclo longo?
2. **Como o lead chega?** Instagram, tráfego pago, indicação, site, WhatsApp direto? (→ vira etiqueta de origem)
3. **Descreva o passo a passo de hoje**, do primeiro "oi" até o fechamento. Cada passo distinto = candidato a estágio.
4. **Tem agendamento no meio?** (avaliação, visita, call, demonstração) — quase sempre é um estágio + marco.
5. **Onde os leads travam?** Objeções comuns (preço, agenda, decisão). (→ etiquetas de objeção)
6. **Quem atende?** Uma pessoa, um time, vendedor específico por etapa?
7. **Vai usar o agente de IA?** Para quê: qualificar, agendar, tirar dúvida e passar pro vendedor?
8. **O que o agente pode dizer?** Preços, planos, prazos que ele está autorizado a informar.

Com as respostas, monte os estágios e, para **cada um**, decida as três dimensões: **pilar** (`category`), **marco** (`conversion_type`), **somar valor** (`compute_value`). Regras práticas:
- Primeiros estágios (lead entra, primeiro contato) → `captacao`, sem marco.
- Estágios de qualificação/agendamento → `qualificacao`; o "virou lead qualificado" recebe `conversion_type: qualified`.
- Estágios com dinheiro na mesa (proposta, negociação, fechado) → `conversao` + `compute_value: true`; "proposta enviada" = `proposal`, "fechou" = `won`, "perdeu" = `lost`.
- O **1º** estágio da lista é o ponto de entrada (novos leads caem nele).

---

## 1) Estética / clínica (harmonização, laser, odonto)

Venda por avaliação presencial; ciclo curto/médio; ticket médio-alto.

| # | Estágio | `category` | `conversion_type` | `compute_value` |
|---|---------|-----------|-------------------|-----------------|
| 1 | Novo lead | captacao | — | false |
| 2 | Em contato | captacao | — | false |
| 3 | Avaliação agendada | qualificacao | qualified | false |
| 4 | Avaliação realizada | qualificacao | — | false |
| 5 | Orçamento enviado | conversao | proposal | **true** |
| 6 | Cliente (fechou) | conversao | won | **true** |
| 7 | Perdido | conversao | lost | false |

- **Etiquetas:** origem (`Instagram`, `Indicação`, `Tráfego`), procedimento (`Botox`, `Preenchimento`, `Laser`), objeção (`Preço`, `Agenda`).
- **Automações:** `novo_contato` → mensagem de boas-vindas; `mudou_de_etapa`(Avaliação agendada) → lembrete no dia; `inativo` → follow-up de reengajamento.
- **Agente:** qualifica (procedimento de interesse, região), agenda avaliação, avisa a recepção. Nunca fecha preço final — isso é na avaliação.

**Pronto para colar (`crm_create_pipeline`):**
```json
{
  "organization": "<id>", "name": "Comercial",
  "stages": [
    { "name": "Novo lead", "category": "captacao" },
    { "name": "Em contato", "category": "captacao" },
    { "name": "Avaliação agendada", "category": "qualificacao", "conversion_type": "qualified" },
    { "name": "Avaliação realizada", "category": "qualificacao" },
    { "name": "Orçamento enviado", "category": "conversao", "conversion_type": "proposal", "compute_value": true },
    { "name": "Cliente", "category": "conversao", "conversion_type": "won", "compute_value": true },
    { "name": "Perdido", "category": "conversao", "conversion_type": "lost" }
  ]
}
```

---

## 2) Agência de marketing / serviços B2B

Ticket alto, ciclo longo, decisão por reunião e proposta.

| # | Estágio | `category` | `conversion_type` | `compute_value` |
|---|---------|-----------|-------------------|-----------------|
| 1 | Lead novo | captacao | — | false |
| 2 | Descoberta | captacao | — | false |
| 3 | Reunião de diagnóstico agendada | qualificacao | qualified | false |
| 4 | Diagnóstico realizado | qualificacao | — | false |
| 5 | Proposta enviada | conversao | proposal | **true** |
| 6 | Em negociação | conversao | — | **true** |
| 7 | Contrato fechado | conversao | won | **true** |
| 8 | Perdido | conversao | lost | false |

- **Etiquetas:** serviço (`Tráfego`, `Social`, `Site`), porte (`PME`, `Enterprise`), objeção.
- **Automações:** `novo_contato` → boas-vindas + descoberta; `mudou_de_etapa`(Reunião agendada) → lembrete; `inativo` → reengajar.
- **Agente:** qualifica (segmento, faturamento, objetivo), agenda a reunião de diagnóstico, passa para o closer.

---

## 3) Infoproduto / mentoria / curso

Aplicação → call de vendas → matrícula.

| # | Estágio | `category` | `conversion_type` | `compute_value` |
|---|---------|-----------|-------------------|-----------------|
| 1 | Lead | captacao | — | false |
| 2 | Engajou | captacao | — | false |
| 3 | Aplicação preenchida | qualificacao | qualified | false |
| 4 | Call de vendas agendada | qualificacao | — | false |
| 5 | Call realizada | conversao | proposal | **true** |
| 6 | Matriculado | conversao | won | **true** |
| 7 | Não avançou | conversao | lost | false |

- **Etiquetas:** produto (`Mentoria`, `Curso`), origem, perfil (`Iniciante`, `Avançado`).
- **Automações:** `etiqueta_aplicada`(Aplicação) → confirmar e agendar call; `inativo` → sequência de nutrição.
- **Agente:** aplica o "filtro" (perguntas de qualificação), agenda a call, marca no kanban.

---

## 4) Imobiliária

Compra/aluguel; visita presencial é o marco central.

| # | Estágio | `category` | `conversion_type` | `compute_value` |
|---|---------|-----------|-------------------|-----------------|
| 1 | Lead novo | captacao | — | false |
| 2 | Em contato | captacao | — | false |
| 3 | Interesse qualificado | qualificacao | qualified | false |
| 4 | Visita agendada | qualificacao | — | false |
| 5 | Visita realizada | conversao | — | false |
| 6 | Proposta / negociação | conversao | proposal | **true** |
| 7 | Fechado | conversao | won | **true** |
| 8 | Perdido | conversao | lost | false |

- **Etiquetas:** tipo (`Apartamento`, `Casa`, `Comercial`), operação (`Compra`, `Aluguel`), faixa de preço.
- **Automações:** `novo_contato` → captar preferências (região, quartos, faixa); `mudou_de_etapa`(Visita agendada) → lembrete + endereço.
- **Agente:** qualifica (operação, região, orçamento, prazo), agenda visita, avisa o corretor responsável.

---

## Depois de criar qualquer funil

1. `crm_list_pipelines` para pegar os `stage_id` reais.
2. Ajuste o que não deu para mandar na criação com `crm_update_stage` (ex.: vincular `nutrition_funnel_id`, mudar cor, corrigir ponto de entrada).
3. Crie as etiquetas aplicando-as onde fizer sentido / oriente o cliente sobre quando usar cada uma.
4. Monte as automações (rascunho) e lembre do passo **publicar no painel**.
5. Configure o agente (se houver plano de IA).
6. Releia tudo com as tools de leitura e apresente o resultado ao cliente.
