# Projetos legados (base Outfit)

Até 27/11/2026 a skill usava a fonte Outfit, raios 14/10 px e rótulos em frase normal. Dois projetos seguem assim e **não precisam migrar** só por causa do novo padrão: `atendimento/sentimento_cdm` e `departamento_pessoal/dashboard_analitico_dp_v2` (Raio-X do DP). Ao mexer neles, mantenha o padrão do próprio projeto. Migre só com pedido do usuário.

## Diferenças

| Aspecto | Legado (Outfit) | Design System Ferramentas |
|---|---|---|
| Fonte | `@fontsource-variable/outfit` | `@fontsource/nunito-sans` + `@fontsource/jetbrains-mono` |
| Raios | card 14, controle 10 | sm 4, md 8, lg 12, xl 16 |
| Rótulos | frase normal ("Visão geral") | Title Case pt-BR ("Visão Geral") |
| Tema | sentimento: classe `.dark`; Raio-X: `data-theme` | `data-theme` |
| Tokens | `--app --surface --line --fg --fg-muted --action` (sentimento) ou `--bg --surface --border --text --accent` (Raio-X) | `--surface-page --surface-card --border-subtle --ink --ink-muted --action-primary` |
| Componentes | Tailwind + componentes React (`Card`, `Button`…) | classes `cdm-*` + componentes React |
| Sidebar | 256/76 px, marcador dourado | 240/72 px, logo centralizada, textura, marcador dourado |

## Migração (quando pedida)

1. Trocar a fonte e importar o `index.css` do template.
2. Mapear tokens antigos para os novos (tabela acima) com busca e troca; conferir contraste nos dois temas.
3. Centralizar rótulos em `textos.js` e passar o teste de Title Case.
4. Trocar `.dark` por `data-theme` (script do `index.html` e `@custom-variant`).
5. Conferir os 5 viewports e gerar o `.exe` de novo.
