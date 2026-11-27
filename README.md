# CDM Skills

Skills de agentes de IA da **CDM Contabilidade** no formato aberto [Agent Skills](https://agentskills.io): cada skill é uma pasta com um `SKILL.md` (frontmatter `name` + `description`) e arquivos de apoio. O mesmo pacote funciona no **Claude Code**, no **Codex** e no **Google Antigravity**.

| Skill | Para que serve |
|---|---|
| [`cdm-fullstack-starter`](skills/cdm-fullstack-starter/SKILL.md) | Cria e padroniza ferramentas internas: FastAPI + React/Vite no Design System CDM Ferramentas, regras de backend, PDF no padrão CDM, `iniciar.bat` e executável Windows |

## Instalar

### Windows (PowerShell)

Todas as skills em todos os agentes:

```powershell
& ([scriptblock]::Create((irm https://raw.githubusercontent.com/cdm-contabilidade/cdm-skills/main/install.ps1)))
```

Só um agente ou só uma skill:

```powershell
& ([scriptblock]::Create((irm https://raw.githubusercontent.com/cdm-contabilidade/cdm-skills/main/install.ps1))) -Agent codex -Skill cdm-fullstack-starter
```

### macOS / Linux / Git Bash

```bash
curl -fsSL https://raw.githubusercontent.com/cdm-contabilidade/cdm-skills/main/install.sh | bash
curl -fsSL https://raw.githubusercontent.com/cdm-contabilidade/cdm-skills/main/install.sh | bash -s -- --agent antigravity
```

### Opções do instalador

| PowerShell | Bash | Valores | Padrão |
|---|---|---|---|
| `-Agent` | `--agent` | `claude`, `codex`, `antigravity`, `all` (aceita vários) | `all` |
| `-Skill` | `--skill` | nome da pasta em `skills/` ou `all` | `all` |
| `-Scope` | `--scope` | `user` (vale em todos os projetos) ou `project` (só neste repositório) | `user` |
| `-Project` | `--project` | pasta do projeto, com `-Scope project` | pasta atual |
| `-Ref` | `--ref` | branch ou tag | `main` |

Reinicie o agente depois de instalar. Rodar de novo **atualiza** (substitui só as skills deste repositório).

### Onde cada agente procura

| Agente | Usuário (`-Scope user`) | Projeto (`-Scope project`) |
|---|---|---|
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| Codex | `~/.codex/skills/` | `.agents/skills/` |
| Antigravity | `~/.gemini/config/skills/` (e o legado `~/.gemini/antigravity/skills/`, só se já existir) | `.agents/skills/` |

### Instalação manual

Copie a pasta `skills/<nome>` inteira para o diretório do agente na tabela acima. No Claude Code também dá para usar `git clone` e um link simbólico para atualizar com `git pull`.

## Usar

- **Claude Code:** `/cdm-fullstack-starter` ou peça em linguagem natural ("crie uma ferramenta CDM para…").
- **Codex:** `$cdm-fullstack-starter` (o arquivo `agents/openai.yaml` define nome e prompt padrão).
- **Antigravity:** o agente ativa a skill pela descrição; mencione "padrão CDM" ou o nome da skill.
- **Outros agentes:** aponte para o [AGENTS.md](AGENTS.md).

## Estrutura

```
skills/
  <nome-da-skill>/
    SKILL.md            obrigatório: frontmatter name + description e o fluxo
    references/         leitura sob demanda
    assets/             logos, templates
    scripts/            utilitários (ex.: create_stack.py)
    agents/openai.yaml  metadados de interface do Codex (opcional)
install.ps1 / install.sh
```

## Adicionar uma skill

1. Crie `skills/<nome>/SKILL.md` com `name: <nome>` (igual ao nome da pasta, minúsculas e hífens) e uma `description` que diga **o que faz e quando usar**.
2. Mantenha o `SKILL.md` curto e leve os detalhes para `references/`.
3. Nada de senhas, tokens, IPs internos ou dados de clientes: **este repositório é público**.
4. Registre a mudança no [CHANGELOG.md](CHANGELOG.md) e abra um pull request.

## Marca

Logos e elementos visuais da CDM Contabilidade em `assets/brand` são de uso exclusivo em ferramentas da CDM. Veja [NOTICE.md](NOTICE.md).
