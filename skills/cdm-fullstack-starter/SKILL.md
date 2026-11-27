---
name: cdm-fullstack-starter
description: Inicializa, estrutura e padroniza ferramentas internas da CDM com FastAPI no backend e React 19 + Vite + Tailwind v4 no frontend, no Design System CDM Ferramentas (Nunito Sans, tokens semânticos, tema claro/escuro por data-theme, AppShell com sidebar, Title Case pt-BR), com regras de backend (somente leitura no Questor/CRM, segredos no .env, autenticação, auditoria, LGPD), relatórios PDF no padrão CDM, iniciar.bat e executável Windows com PyInstaller. Use ao criar um projeto novo, modernizar um protótipo, padronizar um repositório existente nessa arquitetura ou revisar uma tela/ferramenta CDM.
---

# CDM Fullstack Starter

Base para ferramentas internas da CDM. Preserve a lógica de negócio existente: a skill dá a fundação, não inventa domínio, dados ou telas.

**Padrão visual:** Design System CDM Ferramentas (decisão de 27/11/2026), cuja referência viva é a Central de Extração e Emissão do DP. `sentimento_cdm` e Raio-X do DP são legados em Outfit: ao mexer neles, mantenha o padrão do próprio projeto ([references/legacy-projects.md](references/legacy-projects.md)).

## Referências (leia a que a tarefa pede)

| Arquivo | Quando |
|---|---|
| [references/design-system.md](references/design-system.md) | Antes de qualquer CSS, componente, tela ou revisão visual |
| [references/cdm-branding.md](references/cdm-branding.md) | Logos, cores de marca, ícone de produto |
| [references/frontend-react.md](references/frontend-react.md) | Estrutura e regras do frontend |
| [references/backend-python.md](references/backend-python.md) | Estrutura e regras do backend, autenticação, lotes, testes |
| [references/windows-packaging.md](references/windows-packaging.md) | `iniciar.bat`, portas, `.exe`, instalador |
| [references/pdf-reports.md](references/pdf-reports.md) | Relatório PDF ao cliente |
| [references/work-rules.md](references/work-rules.md) | `CLAUDE.md`, especificação, ordem de serviço, linguagem dos dados, entrega |
| [references/legacy-projects.md](references/legacy-projects.md) | Projetos em Outfit e como migrar |

Templates reais em [assets/templates](assets/templates) (`index.css` completo, `AppShell.jsx`, `ui.jsx`, `lib.js`, `titlecase.js`, `comum_pdf.py`). O `index.css` é copiado inteiro; os `.jsx`/`.py` são referência para adaptar, porque dependem de `textos.js`, `auth.jsx` e `config.py` do projeto de origem. Logos oficiais em [assets/brand](assets/brand).

## Fluxo

1. **Inspecionar antes de criar.** Ler `CLAUDE.md`, README e especificações do projeto; reutilizar `backend/`, `frontend/`, logos, tokens e scripts corretos. Não sobrescrever alterações do usuário.
2. **Escolher portas** livres na tabela de [windows-packaging.md](references/windows-packaging.md) e registrá-las lá.
3. **Gerar a base** em projeto vazio: `python scripts/create_stack.py <pasta> --name "<Nome>" --slug <slug> --api-port 8030 --web-port 5190`. O script só cria o que falta (nunca sobrescreve) e copia o `index.css` e as logos.
4. **Backend:** `app.py` com `app` FastAPI, CORS restrito, `GET /health` com nome e versão, rotas em `routers/`, regra em `services/` ou módulo de cálculo puro, `config.py` como único leitor do `.env`. Fontes externas somente leitura.
5. **Frontend:** AppShell (sidebar navy com logo 75 anos centralizada, grupos, marcador dourado, recolher 240→72 px, gaveta no celular, topbar com trilha e tema), `api.js` único, rótulos em `textos.js` com teste de Title Case, estados carregando/erro/vazio em toda tela de dados.
6. **Se a skill `frontend-design` estiver disponível**, use-a como apoio de composição e hierarquia, sem contradizer o Design System.
7. **Windows:** `iniciar.bat` (verifica portas sem matar processos, prepara venv e npm, sobe API e Vite, abre o navegador depois que os dois respondem). Se pedirem distribuição: `desktop_entry.py` + build PyInstaller + `LEIA-ME.txt`, no formato da tabela de entrega.
8. **Documentar:** criar ou atualizar o `CLAUDE.md` no formato de [work-rules.md](references/work-rules.md) e o README com como rodar, configurar e testar.
9. **Verificar:** `pytest` sem rede, `npm test`, `npm run build`, health check respondendo, tela nos viewports 1093 e 1920 px nos dois temas. Se faltar Python ou Node, dizer exatamente o que não foi verificado.

## Regras que não podem faltar

- Tokens semânticos sempre, nenhum hex novo em componente. Claro é o padrão; escuro em grafite, com azul só em ações.
- Tema por `data-theme` aplicado por script inline no `index.html` (preferência salva > sistema), `localStorage` sempre em `try/catch`.
- Title Case pt-BR em rótulos; frase normal em ajuda, banners, erros e texto ao cliente.
- Foco visível, teclado completo, `aria-current`/`aria-expanded`, nada só por cor, `prefers-reduced-motion` desliga animações.
- Nunca rolagem horizontal da página; tabelas rolam dentro do próprio contêiner.
- Segredos só no `.env` (nunca no código, no `.env.example`, no front ou embutidos no `.exe` sem pedido explícito). Senha só como hash.
- Questor e CRM somente leitura; erro de conexão vira 503 com mensagem simples ("Questor indisponível (VPN?)").
- Um número, um cálculo: tela, Excel e PDF usam a mesma função.
- Dados pessoais: testes sintéticos, relatório ao cliente agregado, logs sem dado pessoal.

## Entrega

Relatar arquivos criados ou ajustados, comandos para rodar, verificações feitas e seus resultados, o que ficou pendente e por quê, e decisões visuais inferidas do projeto.
