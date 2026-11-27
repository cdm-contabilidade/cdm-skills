# Frontend React + Vite (padrão CDM)

Consolidado dos projetos `sentimento_cdm`, `dashboard_analitico_dp_v2` (Raio-X do DP) e `central_extracao_emissao_dp`.

## Stack

- React 19, Vite 8, `@vitejs/plugin-react`, Tailwind CSS v4 via `@tailwindcss/vite` (CSS-first: **sem** `tailwind.config.js`), `react-router-dom` 7, `lucide-react` para ícones.
- Fontes por pacote (funcionam offline e no `.exe`): `@fontsource/nunito-sans`, `@fontsource/jetbrains-mono`, importadas no `main.jsx`.
- Bibliotecas já aprovadas para exportação: `exceljs` (Excel), `jspdf` + `html-to-image` (PDF da tela), `jszip`. Biblioteca nova só com ganho claro e o motivo registrado. Fique de olho no tamanho do `.exe` (~70 MB hoje).
- Versões fixas no `package.json` quando o projeto vira `.exe` distribuído (o Raio-X fixa tudo); `^` aceitável em desenvolvimento.
- Scripts: `dev`, `build`, `preview`, `test` (`node --test "src/**/*.test.js"`).

## Estrutura

```
frontend/
  index.html            script inline de tema (antes do React)
  .env.example          só variáveis VITE_* e portas, sem segredo
  vite.config.js        porta estrita + proxy /api
  public/favicon.svg
  src/
    main.jsx            fontes, index.css, providers, router
    App.jsx             rotas + AppShell
    index.css           cópia de assets/templates/frontend/index.css
    api.js              ÚNICO lugar que conhece a URL da API
    textos.js           ROTULOS (Title Case) + rotulo()
    textos.test.js      teste de capitalização
    lib.js              formatação pt-BR, tema, preferências, useApi
    auth.jsx            contexto de sessão/admin (quando houver login)
    components/         AppShell.jsx, ui.jsx, componentes de domínio
    pages/              uma página por rota
    lib/*.js + *.test.js  cálculo puro testado com node --test
    assets/             logos copiadas de assets/brand
```

## Regras

1. **URL da API só em `src/api.js`.** Base `import.meta.env.VITE_API_URL || "/api"`. Nunca `localhost` em componente.
2. **Mesma origem em todo lugar:** em dev o Vite faz proxy de `/api` para a API (o proxy tira o prefixo); no `.exe` o `desktop_entry.py` monta a API em `/api`; na VPS o nginx faz o mesmo. Assim o cookie de sessão é do mesmo site e o CORS quase não é usado.
   ```js
   server: { port: WEB_PORT, strictPort: true, host: "127.0.0.1",
     proxy: { "/api": { target: `http://127.0.0.1:${API_PORT}`, rewrite: (p) => p.replace(/^\/api/, "") } } }
   ```
   Portas lidas de `loadEnv` (`WEB_PORT`, `API_PORT`) com padrão no próprio arquivo.
3. **Cliente HTTP:** `fetch` com `credentials: "include"`; em escrita envia `X-Requested-With: cdm` (a API exige, defesa contra CSRF). Erros viram `ErroApi(mensagem, status, tecnico)`: mensagem em português simples para o usuário; `tecnico` só aparece para admin. Sem rede: "Não foi possível falar com o servidor…". 503 = banco externo fora (Questor/CRM/VPN). 401 chama um handler global que volta ao login. 403: "Você não tem permissão para isso."
4. **Tema:** script inline no `index.html` lê `localStorage` (chave por app, ex. `central-tema`) e senão `prefers-color-scheme`, e grava `document.documentElement.dataset.theme`. Botão de tema com `aria-label` do próximo estado ("Usar Tema Escuro"). Toda leitura/escrita de `localStorage` dentro de `try/catch` (navegação privada).
5. **Preferências de interface** (menu recolhido, filtros, bloco "Entenda" aberto) em `localStorage` com `lerPreferencia/salvarPreferencia`, sempre com valor padrão.
6. **Textos:** todos os rótulos em `textos.js` (`ROTULOS`), em Title Case pt-BR, com teste. Frases (ajuda, banners, erros) podem ficar junto do componente.
7. **Estados:** toda tela que busca dados mostra `Carregando` (skeleton), `Erro` (com "Tentar de Novo") e `Vazio`. Mensagens transitórias por toast (`success`, `info`, `error`) ou banner com `role="status"`.
8. **Acessibilidade:** `:focus-visible` em tudo; `aria-current="page"` na navegação; `aria-expanded`/`aria-controls` em menus e recolhíveis; link "Pular para o Conteúdo"; modal com Esc e foco preso; nada que dependa só de hover ou só de cor.
9. **Cálculo fora da tela:** regra de negócio que roda no navegador fica em `src/lib/*.js` como função pura, com teste `node --test` ao lado. **Um número, um cálculo**: tela, Excel e PDF chamam a mesma função.
10. **Configuração fora do código:** limites, faixas e textos de ajuda em JSON (`src/config/*.json` ou servidos pela API), com `_comentario`, `versao`, `aprovadoPor`.
11. **Filtros globais** (ex.: grupos, período) guardados no navegador e anexados pelo `api.js` às rotas que os aceitam, não repetidos em cada página.
12. **Bloco "Entenda Esta Página"** recolhível abaixo do título nas telas analíticas, aberto na 1ª visita, texto vindo de configuração.
13. Exportações (Excel/PDF/ZIP) com nome de arquivo previsível e a base explícita (período, data de geração).

## Templates de referência

Em [../assets/templates/frontend](../assets/templates/frontend), tirados da Central (dependem de `textos.js` e `auth.jsx` dela, então **adapte**, não copie às cegas):
- `index.css`: Design System completo (copie inteiro).
- `AppShell.jsx`: sidebar, gaveta, topbar, status das integrações, tema.
- `ui.jsx`: `Dots`, `PageTitle`, `Banner`, `Vazio`, `Carregando`, `Erro`, pílulas, `ProgressoLote`, `Log`, `Toggle`, `ValorKpi`, `Modal`.
- `lib.js`: tema, preferências, formatação pt-BR, `plural`, `useApi` com intervalo.
- `titlecase.js`: `rotulo()` e `toTitleCasePtBR()` para o teste.
