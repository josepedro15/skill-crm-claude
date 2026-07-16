# skill-crm-claude

Skill de **Claude Code** que orienta um agente a **configurar uma organização inteira no CRPro** (crpro.com.br) pelo servidor MCP do CRPro: funil/Kanban (estágios, pilares de jornada, marcos de conversão, valores), etiquetas, automações e o agente de IA.

## O que tem aqui

```
skills/
  configurar-organizacao-crpro/
    SKILL.md                          # fluxo de onboarding + regras de ouro
    reference/
      catalogo-tools.md               # as 25 tools do MCP (schemas exatos, erros)
      automacoes.md                   # gatilhos, nós, edges, exemplo de workflow
      prompt-do-agente.md             # system_prompt, ajustes, follow-ups, tools do agente
      playbooks-por-nicho.md          # entrevista + 4 nichos mapeados em funil completo
```

## Como usar (instalar a skill)

**Claude Code — skill pessoal** (fica disponível em qualquer projeto):
```bash
mkdir -p ~/.claude/skills
cp -R skills/configurar-organizacao-crpro ~/.claude/skills/
```

**Claude Code — skill de um projeto** (só naquele repositório): copie a pasta para `.claude/skills/` do projeto.

Depois, dentro de uma sessão do Claude Code que tenha o **MCP `crpro` conectado**, é só pedir algo como _"configura minha organização no CRPro"_ / _"cria meu funil de vendas"_ que a skill é acionada.

## Conectar o MCP do CRPro

Gere um token em **Configurações → Conta → "Conecte sua IA"** no painel do CRPro e adicione o servidor ao seu cliente MCP:

```json
{
  "mcpServers": {
    "crpro": {
      "url": "https://crpro.com.br/api/mcp",
      "headers": { "Authorization": "Bearer SEU_TOKEN_AQUI" }
    }
  }
}
```

> **Temporário** (enquanto o MCP não está na produção): use o ambiente de teste trocando a URL por `https://prototipodev.crpro.com.br/api/mcp` — o token é gerado no painel do próprio prototipodev, no mesmo caminho. Mesmas tools, mesmo formato.

O token carrega os escopos (`crm`, `reports`, `automations`, `agent` — leitura/escrita) e opera nas organizações onde o dono do token é membro. Escritas estruturais (funil, estágio, automação, agente) exigem papel **owner/manager**.

## Escopo

A skill cobre **apenas** o que o MCP do CRPro expõe (25 tools). Não envia mensagens no WhatsApp, não cria contas/organizações, não mexe em cobrança, não publica automações — essas ações são feitas por humano no painel do CRPro.
