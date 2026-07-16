# skill-crm-claude

Skill operacional para **consultar, administrar e configurar organizações no CRPro** pelo MCP. A instalação deste repositório inclui aderência à organização **Nexo org2**, além do fluxo genérico de onboarding.

## Conteúdo

```text
skills/configurar-organizacao-crpro/
├── SKILL.md
├── reference/
│   ├── organizacao-nexo-org2.md
│   ├── catalogo-tools.md
│   ├── automacoes.md
│   ├── prompt-do-agente.md
│   └── playbooks-por-nicho.md
└── templates/
    └── hermes-mcp-crpro.yaml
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

Configure o MCP no `config.yaml` usando o bloco completo de
[`templates/hermes-mcp-crpro.yaml`](skills/configurar-organizacao-crpro/templates/hermes-mcp-crpro.yaml).
O template usa `${CRPRO_MCP_TOKEN}` e uma **allowlist explícita de 28 tools**;
`agent_delete_tool` não fica exposta ao agente.

Valide com:

```bash
hermes --profile <profile> mcp test crpro
hermes --profile <profile> config check
```

O carregador de skills é inicializado no começo da sessão. Reinicie o gateway/profile ou inicie uma nova sessão após instalar.

## Compatibilidade

Esta distribuição tem como alvo o **Hermes Agent**. O frontmatter usa extensões
Hermes (`version`, `author`, `required_environment_variables` e
`metadata.hermes`) para configuração segura e descoberta. Ele não é anunciado
como compatível com o validador estrito do Agent Skills/Claude Code sem uma
etapa de conversão que remova essas extensões.

## Escopo

A skill cataloga as 29 tools atuais do MCP e expõe **28 por padrão** para:

- organizações, métricas, contatos, cards, funis, etapas e tags;
- workflows em rascunho e status de automações publicadas;
- prompt, configurações, follow-ups e tools do agente de IA.

Ela não cria contas/organizações, não gerencia cobrança, não publica versões de automação e não oferece envio direto arbitrário de WhatsApp. O nó `enviar_mensagem` existe dentro de workflows e respeita regras de sessão/template do WhatsApp.

## Segurança operacional

- Toda sessão começa com `list_organizations`.
- Escritas usam IDs relidos do MCP e terminam com verificação.
- Alterações com efeito externo ou estrutural exigem diff/confirmação quando não foram solicitadas explicitamente.
- `agent_delete_tool` permanece permanentemente fora da allowlist segura; é irreversível.
- Tokens reais são rejeitados pela validação do repositório.

## Validação

```bash
python3 -m pip install --require-hashes -r requirements-ci.txt
python3 scripts/validate_skill.py
python3 scripts/test_validator.py
python3 scripts/smoke_endpoint.py
```

A validação confere:

- frontmatter e extensões Hermes;
- referências locais inline, por referência e por âncora;
- catálogo exato com 29 tools e allowlist segura com 28;
- estrutura dos casos e contrato comportamental determinístico em `evals/skill-cases.yaml`;
- ausência de credenciais concretas e metadados/PII operacionais no tip público;
- rota HTTPS exata do MCP, sem redirects e sem enviar autenticação.
