# Instruções para agentes

Este repositório guarda skills no formato Agent Skills. Se o seu agente não carrega skills automaticamente:

1. Liste `skills/*/SKILL.md` e leia o frontmatter (`name`, `description`) de cada um.
2. Quando a tarefa combinar com a `description`, leia o `SKILL.md` inteiro e siga o fluxo dele.
3. Abra os arquivos de `references/`, `assets/` e `scripts/` só quando o `SKILL.md` mandar; os caminhos são relativos à pasta da skill.

Para instalar no Claude Code, Codex ou Antigravity, veja o [README.md](README.md).

Ao editar uma skill: mantenha `name` igual ao nome da pasta, não inclua segredos nem dados de clientes (repositório público) e registre a mudança no `CHANGELOG.md`.
