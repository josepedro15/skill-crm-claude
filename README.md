# skill-crm-claude

Skill operacional para **consultar, administrar e configurar organizações no CRPro** pelo MCP. A instalação deste repositório inclui aderência à organização **Nexo org2** do José Pedro, além do fluxo genérico de onboarding.

## Conteúdo

```text
skills/configurar-organizacao-crpro/
├── SKILL.md
└── reference/
    ├── organizacao-nexo-org2.md
    ├── catalogo-tools.md
    ├── automacoes.md
    ├── prompt-do-agente.md
    └── playbooks-por-nicho.md
```

## Instalação no Hermes Agent

Copie a pasta da skill para o profile desejado:

```bash
mkdir -p ~/.hermes/profiles/<profile>/skills/crm
cp -R skills/configurar-organizacao-crpro \
  ~/.hermes/profiles/<profile>/skills/crm/
```

Configure o segredo no `.env` do profile, nunca no repositório:

```dotenv
CRPRO_MCP_TOKEN=<token-gerado-no-painel>
```

Configure o MCP no `config.yaml`:

```yaml
mcp_servers:
  crpro:
    url: https://prototipodev.crpro.com.br/api/mcp
    headers:
      Authorization: Bearer ${CRPRO_MCP_TOKEN}
    sampling:
      enabled: false
    enabled: true
```

Valide com:

```bash
hermes --profile <profile> mcp test crpro
hermes --profile <profile> config check
```

O carregador de skills é inicializado no começo da sessão. Reinicie o gateway/profile ou inicie uma nova sessão após instalar.

## Instalação no Claude Code

```bash
mkdir -p ~/.claude/skills
cp -R skills/configurar-organizacao-crpro ~/.claude/skills/
```

Conecte o mesmo endpoint MCP com o token em um secret/env do cliente. Não versione o bearer token.

## Escopo

A skill usa as 25 tools atuais do MCP para:

- organizações, métricas, contatos, cards, funis, etapas e tags;
- workflows em rascunho e status de automações publicadas;
- prompt, configurações, follow-ups e tools do agente de IA.

Ela não cria contas/organizações, não gerencia cobrança, não publica versões de automação e não oferece envio direto arbitrário de WhatsApp. O nó `enviar_mensagem` existe dentro de workflows e respeita regras de sessão/template do WhatsApp.

## Segurança operacional

- Toda sessão começa com `list_organizations`.
- Escritas usam IDs relidos do MCP e terminam com verificação.
- Alterações com efeito externo ou estrutural exigem diff/confirmação quando não foram solicitadas explicitamente.
- `agent_delete_tool` deve permanecer fora do filtro padrão; é irreversível.
- Tokens reais são rejeitados pela validação do repositório.

## Validação

```bash
python3 -m pip install pyyaml
python3 scripts/validate_skill.py
python3 scripts/smoke_endpoint.py
```

A validação confere:

- frontmatter YAML;
- referências locais;
- catálogo com 25 tools;
- casos positivos, negativos e comportamentais em `evals/skill-cases.yaml`;
- ausência de tokens MCP plausíveis;
- rota HTTP do MCP sem enviar autenticação.
