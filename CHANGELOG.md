# Changelog

## 1.0.0 · 27/11/2026

### cdm-fullstack-starter
- Padrão visual passa a ser o **Design System CDM Ferramentas** (Nunito Sans + JetBrains Mono, tokens `--surface-*`/`--ink-*`, `data-theme`, Title Case pt-BR, AppShell com logo de 75 anos). Projetos em Outfit ficam documentados como legados.
- Novas referências: `design-system`, `frontend-react`, `backend-python`, `pdf-reports`, `work-rules`, `legacy-projects`. `windows-packaging` ganha a tabela de portas e os formatos de entrega.
- Templates reais da Central de Extração (`index.css`, `AppShell.jsx`, `ui.jsx`, `lib.js`, `titlecase.js`, `comum_pdf.py`) e logos novas.
- `create_stack.py` reescrito: gera backend, frontend, `iniciar.bat`, `desktop_entry.py` (com `/docs` fechado no executável) e `build_windows.ps1`; nunca sobrescreve arquivos.
- Instaladores `install.ps1` e `install.sh` para Claude Code, Codex e Antigravity.
