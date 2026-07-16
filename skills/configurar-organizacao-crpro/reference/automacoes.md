# Automações (workflows) via MCP

## Ciclo de vida — leia antes de criar

```
automation_create_workflow  →  status: "draft"   (você faz)
        ↓  (um HUMANO publica no painel: Configurações → Automações)
     versão publicada
        ↓  automation_set_status status:"active"  (você faz)
      automação rodando
```

- `automation_create_workflow` **sempre** cria rascunho. Nunca publica.
- Ativar (`automation_set_status`) uma automação **sem versão publicada** → `validation_error`. **Avise a pessoa** que ela precisa abrir o painel e clicar em publicar antes.
- A validação da definição (nós/gatilho/config) roda **na criação**: config errada → `validation_error` com a 1ª mensagem de erro do schema, e **nada é criado** (sem workflow órfão).

## Formato do input

```jsonc
{
  "organization": "<id>",
  "name": "Boas-vindas a novo lead",
  "trigger": { "type": "<gatilho>", "config": { /* ver abaixo */ } },
  "steps": [
    { "id": "msg1", "type": "enviar_mensagem", "config": { ... } },
    { "id": "wait1", "type": "esperar", "config": { ... } }
  ],
  "edges": [ /* opcional; omitido = cadeia linear gatilho→steps[0]→steps[1]... */ ]
}
```

- O nó-gatilho tem id fixo **`"gatilho"`** (não vem no input). Ao montar `edges` manualmente, ligue a partir de `"gatilho"`.
- `steps[].id` é um rótulo livre seu (único), usado para conectar `edges`.
- **Omita `edges`** para uma cadeia linear automática. Só use `edges` quando houver ramificação (nós `condicao`/`interpretar_resposta`).

## Gatilhos (`trigger.type` + `config`)

| `type` | `config` obrigatório | Dispara quando |
|--------|----------------------|----------------|
| `manual` | `{}` | Acionado à mão. |
| `novo_contato` | `{}` | Um contato novo entra. |
| `mudou_de_etapa` | `{ "stage_id": "<uuid>" }` | Um deal entra naquela etapa. Pegue o `stage_id` em `crm_list_pipelines`. |
| `etiqueta_aplicada` | `{ "etiqueta": "<nome>" }` | Aquela tag é aplicada a um contato. |
| `inativo` | `{ "regua": { "inclui": [<condição>], "exclui": [<condição>] } }` | Contato fica sem responder conforme a régua. |

> `<condição>` na `regua` tem a **mesma forma do nó `condicao`**: `{ campo:("etiqueta"\|"etapa"\|"campo"\|"dias_sem_resposta"\|"variavel"), operador:("contem"\|"nao_contem"\|"igual"\|">="\|"<="\|"="), valor(string, ≥1), campo_nome? }`. `inclui` = precisa bater; `exclui` = não pode bater (ambos combinam com E). ⚠️ **`valor` é sempre string** (ex.: `"30"`, não `30`). A régua `inativo` é sutil — se não tiver certeza, crie a automação sem esse gatilho e oriente o cliente a montar a régua pelo painel.
| `formulario_enviado` | `{ "form_id": "<uuid>" }` | Um formulário de captura é enviado. |

> O gatilho `google_sheets_new_lead` **não** é disponível via MCP. Só os 6 acima.

## Nós/passos (`steps[].type` + `config`)

| `type` | `config` |
|--------|----------|
| `enviar_mensagem` | `{ canal:"whatsapp", texto(≥1), midia_url?, midia_tipo?("image"\|"video"\|"audio"\|"document"), delivery_mode?("session"\|"template"\|"auto", def "session"), template_name?, template_language?(ex "pt_BR"), template_params?[] }`. `delivery_mode` "template"/"auto" **exige** `template_name` + `template_language`. |
| `esperar` | `{ modo:"duracao", segundos(>0) }` **ou** `{ modo:"dia_horario", dias(≥0), horario("HH:mm") }`. |
| `aplicar_etiqueta` | `{ etiqueta(≥1) }` |
| `remover_etiqueta` | `{ etiqueta(≥1) }` |
| `mover_etapa` | `{ stage_id(≥1, obrigatório), pipeline_id? }` |
| `avisar_vendedor` | `{ destinatario(def "responsavel", ou um user_id), texto(≥1) }` |
| `atribuir_responsavel` | `{ user_id(≥1) }` |
| `adicionar_nota` | `{ texto(≥1) }` |
| `criar_lembrete` | `{ titulo(≥1), offset_minutos(>0) }` |
| `alterar_status_conversa` | `{ status:("open"\|"closed") }` |
| `registrar` | `{ destino:("variavel"\|"campo_contato"\|"contador"), chave(≥1), valor? }` |
| `condicao` | `{ campo:("etiqueta"\|"etapa"\|"campo"\|"dias_sem_resposta"\|"variavel"), operador:("contem"\|"nao_contem"\|"igual"\|">="\|"<="\|"="), valor(≥1), campo_nome? }` — **ramifica** (ver edges). |
| `interpretar_resposta` | Espera e classifica a resposta do lead de forma **determinística** (palavra-chave/faixa, **sem IA**). `modo`: `numero_faixa` `{ min, max, ramos[]{rotulo,valor}, texto_repergunta, timeout_segundos?, limite_tentativas? }` · `sim_nao` `{ palavras_sim[], palavras_nao[], texto_repergunta, ... }` · `contem` `{ termos[]{rotulo,valor}, texto_repergunta, ... }` · `qualquer` `{ texto_repergunta, ... }`. **Ramifica.** |

### Ramificação (`edges[].ramo`)

Nós `condicao` e `interpretar_resposta` têm mais de uma saída. Para rotear, **use `edges` explícitos** com o campo `ramo`:
- `condicao`: ramos `"sim"` e `"nao"`.
- `interpretar_resposta`: o `ramo` é o `valor` de cada opção em `ramos`/`termos` (ou a faixa, no `numero_faixa`).

## Exemplo 1 — cadeia linear (sem edges)

Boas-vindas + etiqueta, ao entrar um novo contato:

```json
{
  "organization": "<id>",
  "name": "Boas-vindas a novo lead",
  "trigger": { "type": "novo_contato", "config": {} },
  "steps": [
    { "id": "saudacao", "type": "enviar_mensagem",
      "config": { "canal": "whatsapp", "texto": "Oi! Que bom te ver por aqui 👋 Como posso ajudar?" } },
    { "id": "espera", "type": "esperar", "config": { "modo": "duracao", "segundos": 86400 } },
    { "id": "marca", "type": "aplicar_etiqueta", "config": { "etiqueta": "Novo lead" } }
  ]
}
```
`edges` omitido → `gatilho → saudacao → espera → marca`.

## Exemplo 2 — com ramificação (edges)

Pergunta sim/não e ramifica:

```json
{
  "organization": "<id>",
  "name": "Qualificação rápida",
  "trigger": { "type": "etiqueta_aplicada", "config": { "etiqueta": "Interessado" } },
  "steps": [
    { "id": "pergunta", "type": "interpretar_resposta",
      "config": { "modo": "sim_nao", "palavras_sim": ["sim","quero","bora"], "palavras_nao": ["nao","não","depois"],
                  "texto_repergunta": "Só pra confirmar: você quer falar com um consultor agora? (sim/não)" } },
    { "id": "avisa", "type": "avisar_vendedor", "config": { "destinatario": "responsavel", "texto": "Lead quer atendimento agora!" } },
    { "id": "nota", "type": "adicionar_nota", "config": { "texto": "Lead pediu para ser contatado depois." } }
  ],
  "edges": [
    { "de": "gatilho",  "para": "pergunta" },
    { "de": "pergunta", "para": "avisa", "ramo": "sim" },
    { "de": "pergunta", "para": "nota",  "ramo": "nao" }
  ]
}
```

## Para onde cada mensagem vai (importante)

- `enviar_mensagem` → sempre para o **contato da conversa** que disparou a automação. Não dá para mandar para um número arbitrário por aqui.
- `avisar_vendedor` → para o `responsavel` (dono do contato) ou um `user_id` — precisa ser **um usuário do CRM**.
- Avisar um **número externo** (ex.: a cozinha, um parceiro) que **não é usuário do CRM** só é possível pela tool do **agente de IA** `notify_whatsapp` (`config.notify_phone`) — ou seja, depende de ter o agente ligado.

### Janela e templates do WhatsApp

`enviar_mensagem` é um nó de workflow, não uma tool de envio direto. Em uma conversa com janela de atendimento aberta, `delivery_mode: "session"` pode usar texto livre. Fora da janela permitida pelo WhatsApp, use `delivery_mode: "template"` ou `"auto"` com `template_name`, `template_language` e parâmetros aprovados. Um workflow de reengajamento não deve presumir que texto livre será entregue após horas/dias de inatividade.

Antes de ativar uma automação que envia mensagens, confirme o template e o efeito externo com o operador.

## Regra de ouro

- **Não centralize o agente de IA nas automações.** Para interpretar respostas, prefira `interpretar_resposta` (determinístico) — não delegue à IA. Automação e agente de IA são camadas separadas.
- **Cuidado com saudação dupla:** uma automação `novo_contato` de boas-vindas + `greeting_message` do agente + a saudação no `system_prompt` podem disparar juntas. Escolha **uma** fonte de saudação.
- Depois de criar, releia com `automation_list_workflows` e lembre a pessoa do passo **publicar no painel**.
