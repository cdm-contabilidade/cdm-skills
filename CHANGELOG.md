# Changelog

## 1.0.1 · 27/11/2026

### cdm-fullstack-starter
- **Correção:** no duplo clique, as janelas da API e da tela fechavam quando o `iniciar.bat` terminava (abertas com `start`, eram filhas do `.bat`, que roda em `cmd /c`). Agora o `iniciar.bat` abre as duas por `scripts\abrir_janela.ps1` (WMI `Win32_Process.Create`), fora da árvore do `.bat`. Conferido: servidores no ar 30 s depois de o `.bat` fechar.
- Executável: `/docs` e `/openapi.json` fechados por padrão (`APP_ENV=production` no `desktop_entry.py`). Conferido: 404 no `.exe`.
- `windows-packaging.md`: registra por que não usar `start` no `iniciar.bat`.

### Instaladores
- O caminho legado do Antigravity (`~/.gemini/antigravity/skills`) só é atualizado se já existir.

## 1.0.0 · 27/11/2026

### cdm-fullstack-starter
- Padrão visual passa a ser o **Design System CDM Ferramentas** (Nunito Sans + JetBrains Mono, tokens `--surface-*`/`--ink-*`, `data-theme`, Title Case pt-BR, AppShell com logo de 75 anos). Projetos em Outfit ficam documentados como legados.
- Novas referências: `design-system`, `frontend-react`, `backend-python`, `pdf-reports`, `work-rules`, `legacy-projects`. `windows-packaging` ganha a tabela de portas e os formatos de entrega.
- Templates reais da Central de Extração (`index.css`, `AppShell.jsx`, `ui.jsx`, `lib.js`, `titlecase.js`, `comum_pdf.py`) e logos novas.
- `create_stack.py` reescrito: gera backend, frontend, `iniciar.bat`, `desktop_entry.py` (com `/docs` fechado no executável) e `build_windows.ps1`; nunca sobrescreve arquivos.
- Instaladores `install.ps1` e `install.sh` para Claude Code, Codex e Antigravity.
