# Design System CDM Ferramentas

Padrão visual oficial das ferramentas internas da CDM (decisão de 27/11/2026). Origem: Central de Extração e Emissão do DP (`departamento_pessoal/central_extracao_emissao_dp`), que a especificação declara "ferramenta de referência". A implementação completa e testada está em [../assets/templates/frontend/index.css](../assets/templates/frontend/index.css): copie esse arquivo para `frontend/src/index.css` em vez de reescrever os tokens.

O documento "Design System CDM Ferramentas" é a fonte original. Se você tiver acesso a ele, ele vence este resumo; se não, vale o `index.css` do template.

## 1. Regras gerais

- **Tokens, não valores soltos.** Cor, espaço, raio, sombra e duração vêm das variáveis CSS. Nenhum hex novo em componente.
- **Tema por atributo:** `data-theme="light|dark"` no `<html>`, aplicado por script inline no `index.html` antes do React (sem piscar). Tailwind: `@custom-variant dark (&:where([data-theme="dark"], [data-theme="dark"] *));`.
- **Claro é o padrão institucional.** Escuro em grafite neutro (`#171717` / `#222222`); azul só em ações, foco e indicadores, nunca dominando fundo, cards ou header.
- Estados (sucesso, atenção, erro, vazio, carregando) sempre com **texto**, nunca só cor.

## 2. Tokens

### Marca (iguais nos dois temas, exceto o ajuste de luminosidade no escuro)

| Token | Claro | Uso |
|---|---|---|
| `--brand-vinho` | `#71211a` | Marca, eyebrow, marcador institucional |
| `--brand-navy` | `#1a2c52` | Sidebar (shell), faixa do PDF, ícone de modelo |
| `--brand-azul` | `#1a4e85` | Ação primária, foco, links |
| `--brand-dourado` | `#ebaa35` | Indicador do item ativo, atenção, carregador |
| `--brand-tijolo` | `#9c3d3b` | Vinho suave (apoio) |
| `--brand-preto` | `#1d1d1b` | Texto |

### Semânticos

| Grupo | Tokens |
|---|---|
| Superfícies | `--surface-page` `--surface-card` `--surface-sunken` `--surface-hover` `--surface-selected` `--surface-shell` `--surface-shell-hover` |
| Bordas | `--border-subtle` `--border-strong` |
| Texto | `--ink` `--ink-muted` `--ink-on-shell` `--ink-on-shell-muted` `--ink-brand` |
| Ação | `--action-primary` `--action-primary-hover` `--on-action-primary` `--focus-ring` |
| Status | `--status-{danger,warning,success,info,neutral}` e `-bg` de cada |
| Outros | `--overlay` `--shadow-sm` `--shadow-md` `--shadow-lg` `--shell-divider` `--shadow-up` |
| Medidas | `--sidebar-w: 240px` `--sidebar-w-collapsed: 72px` `--topbar-h: 56px` `--wizard-foot-h: 56px` |

Utilitários Tailwind ligados por `@theme inline`: `bg-page`, `bg-card`, `bg-sunken`, `bg-selected`, `text-ink`, `text-muted`, `text-brand`, `text-action`, `text-danger|warning|success`, `border-subtle|strong`, `text-dourado`, `text-vinho`.

### Paleta de gráficos

Séries categóricas em ordem fixa (validada no Raio-X do DP): `--viz-1 #2a78d6` azul, `--viz-2 #eb6834` laranja, `--viz-3 #1baf7a` verde-água, `--viz-4 #eda100` amarelo, `--viz-5 #e87ba4` magenta, `--viz-6 #008300` verde, `--viz-7 #6250d6` violeta, `--viz-8 #e34948` vermelho, `--viz-outros #9a9892`. Escuro: `#3987e5 #d95926 #199e70 #c98500 #d55181 #008300 #9085e9 #e66767 #77756f`. Adicione ao `index.css` quando o projeto tiver gráficos.

## 3. Tipografia

- **Nunito Sans** (substituta oficial da Avenir Next enquanto não houver licença web) + **JetBrains Mono** para código, IDs e logs. Pacotes: `@fontsource/nunito-sans`, `@fontsource/jetbrains-mono` (funciona offline e no .exe).
- Base: `400 14px/20px`. Classes: `.h1` 700 24/30 · `.h3` 600 15/20 · `.small` 400 12/16 · `.overline` 700 11/14, MAIÚSCULAS, tracking 0.06em, `--ink-muted` · `.kpi` 700 28/32 · `.code` mono 12/18.
- Números, valores e métricas: `.tnum` (`font-variant-numeric: tabular-nums`).
- Título de página: `PageTitle` com eyebrow (overline), parte forte + parte leve ("**Central de** Emissão") e os pontos da marca.

## 4. Forma, espaço e movimento

- Raios: `--radius-sm 4px` (skeleton, chips pequenos) · `--radius-md 8px` (botões, campos) · `--radius-lg 12px` (cards) · `--radius-xl 16px` (modais). Pílulas: `9999px`, só para status.
- Espaçamento em múltiplos de 4: 4, 8, 12, 16, 24, 32.
- Sombras discretas; hierarquia vem de superfície e borda.
- Movimento: `--motion-fast 120ms` (hover, foco, toggle) · `--motion-base 200ms` (entradas, abas, chips) · `--motion-slow 320ms` (modais, gaveta, progresso) · `--ease-standard cubic-bezier(.2,0,0,1)` · `--ease-exit cubic-bezier(.4,0,1,1)`.
- Onde animar: troca de página (fade + subida 4 px, classe `.cdm-enter` com `key={pathname}`), hover de card clicável (sobe 1 px + `--shadow-md`), KPI conta de 0 ao valor na 1ª carga (600 ms, uma vez), barra de progresso, linha de tabela que mudou de status (pisca `--surface-selected` 800 ms), modal (overlay fade + escala 0,98→1), indicador dourado do menu desliza.
- Não fazer: nada acima de 400 ms (exceto KPI e carregador), animar centenas de linhas, mover botões enquanto o usuário clica, spinner de página inteira (use skeleton).
- `prefers-reduced-motion: reduce` desliga tudo.
- **Carregador da marca:** 7 pontos (`.cdm-dots`), vinho a 35%, um dourado por vez, ciclo de 1,4 s. Use ao iniciar operação longa e em telas de espera.

## 5. Componentes (classes `cdm-*` no `index.css`; React em `ui.jsx`)

| Componente | Regra principal |
|---|---|
| Botão `.cdm-btn` | `--primary` (azul), `--secondary` (borda forte), `--ghost`, `--danger`; tamanhos `--sm` 30 px, padrão 36 px, `--lg` 44 px; `--icon` quadrado; `.is-loading` gira o ícone; desabilitado com opacidade .45 |
| Campo `.cdm-field` / `.cdm-label` / `.cdm-input` / `.cdm-select` / `.cdm-help` | Rótulo acima do campo; ajuda abaixo em frase normal |
| Card `.cdm-card` | Superfície + borda sutil, raio 12 |
| KPI `.cdm-kpi` + `ValorKpi` | Número `.kpi` tabular, rótulo overline |
| Pílula `.cdm-pill--{success,warning,danger,info,neutral,running,outline}` | Só status; ícone + texto; spinner só em "Em Execução" |
| Banner `.cdm-banner--{info,success,warning,danger}` | Frase normal; `role="status"` ou `alert` |
| Tabela `.cdm-table` / `--compact` / `.cdm-table-wrap` | Rolagem horizontal só dentro do wrap; 1ª coluna fixa abaixo de 1280 px; nomes com `overflow-wrap:anywhere`, nunca cortados sem tooltip |
| Abas `.cdm-tabs` / `.cdm-tab` | Filtráveis, com contagem |
| Stepper `.cdm-stepper` / `.cdm-stepper-compacto` | Número cresce .9→1 na etapa atual; check desenhado ao concluir; compacto "Etapa 2 de 4 · Lote de Clientes" abaixo de 768 px |
| Modal `.cdm-modal` / `--largo` | `width: min(520px, calc(100vw - 32px))`; rola dentro acima de 85vh; fecha com Esc |
| Toggle, Check, Chip, Escolha (`.cdm-escolha`, cartões radio), Progresso, Log (`.cdm-log`, mono), Skeleton, Vazio (`.cdm-empty`), Lista com check, DL | Ver `index.css` e `ui.jsx` |

Estados obrigatórios por tela de dados: **Carregando** (skeleton), **Erro** (frase simples + "Tentar de Novo"; detalhe técnico só para admin), **Vazio** (ícone + título + ação).

## 6. Padrões de tela

### AppShell
- Sidebar navy (`--surface-shell`) com a textura `padrao-sidebar.png` por cima, logo branca **centralizada** (40 px de altura; 24 px de respiro acima, 16 abaixo), nome da ferramenta e departamento centralizados abaixo, separador 1 px `--shell-divider`.
- Navegação em grupos (overline), item ativo com fundo + **marcador dourado** + `aria-current="page"`; badge com contagem; itens só de admin com cadeado e dica "Somente Administradores".
- Rodapé da sidebar: status das integrações em uma linha (ponto verde/vermelho + nome; detalhe no `title`) e botão "Verificar Agora".
- Botão recolher/expandir com `aria-expanded`, `aria-controls` e `aria-label` do próximo estado; recolhida = 72 px, só ícones, tooltip, logo a 28 px; preferência salva no navegador.
- Topbar 56 px: botão de menu (gaveta), trilha (breadcrumb, último item em negrito com `aria-current`), à direita pílula "Administrador", botão de tema e avatar.
- Link "Pular para o Conteúdo" como primeiro foco.

### Anatomia de ferramenta de lote (padrão da Central)
Painel → Nova Execução (wizard de 4 etapas: Modelo, Lote, Parâmetros, Revisão) → Em Andamento → Histórico → Configuração.
- **Painel:** KPIs do mês, execução em andamento, ciclo por modelo, itens que exigem ação.
- **Wizard:** rodapé fixo de 56 px (`position: sticky; bottom: 0`, borda superior + `--shadow-up`), "Voltar" fantasma à esquerda, primário com rótulo + `chevron-right` à direita, "Etapa N de 4" no centro (≥1280 px). Resumo lateral fixo à direita (340 px ≥1440; 300 px até 1280; abaixo vira barra recolhível acima do rodapé). Botão final repete a quantidade: "Iniciar 474 Relatórios".
- **Em Andamento:** progresso por estado, abas filtráveis, log ao vivo, pausar, cancelar, reprocessar falhas.
- **Histórico:** execuções com resultado, ZIP, CSV e "Repetir com o Mesmo Lote".

### Conteúdo Protegido
Cartão bloqueado (ícone `lock`, título "… Protegido", texto curto, botão secundário "Desbloquear") que abre o modal "Acesso de Administrador" (Usuário, Senha com mostrar/ocultar, "Entrar", "Cancelar"). O conteúdo **não é enviado ao navegador** enquanto bloqueado. Depois de entrar: pílula "Administrador" + botão "Bloquear"; sessão expira em 30 min e o cartão volta a bloquear sozinho.

### Alerta de Já Gerado
Banner warning acima da tabela ("Este mês já geramos X para 38 dos 474 clientes selecionados." + última geração) e **três cartões de escolha** (radio), não botões soltos: A "Continuar com os Demais (436)" (padrão; some se não houver pendentes), B "Forçar Nova Geração (474)" (lista com checkbox + Motivo obrigatório + confirmação), C "Ver no Histórico". Linhas já geradas ganham pílula neutra "Gerado em 25/11".

## 7. Responsividade

Viewports de teste obrigatórios: **1093** (1366×768 a 125%), **1280**, **1536**, **1920** e **768** px.

| Faixa | Sidebar | Conteúdo | Tabelas |
|---|---|---|---|
| ≥ 1440 | 240 px | máx. 1320 px centralizado | normais |
| 1280–1439 | 240 px | fluido | normais |
| 1024–1279 | recolhida automática (72 px) | fluido | rolagem interna, 1ª coluna fixa |
| 768–1023 | gaveta (overlay, abre no topbar) | fluido | idem |
| < 768 | gaveta | 1 coluna | cartões por linha (opcional) |

KPIs 4 → 2 → 1 colunas; grades de cards 3 → 2 → 1. Sem `width` fixo em contêiner de conteúdo; `min-width: 0` em filhos de flex/grid. **Nunca** rolagem horizontal da página.

## 8. Conteúdo e linguagem

- **Title Case pt-BR** em menu, títulos de página e cartão, abas, etapas, botões, links de ação, rótulos de campo, cabeçalhos de tabela e pílulas: maiúscula nas palavras principais; minúsculas (fora da 1ª palavra) `a o as os à ao aos de da do das dos e em na no nas nos para por pela pelo com sem até ou como`; siglas intactas (CRM, PDF, CSV, ZIP, API, CNPJ, DP, TI); nomes vindos de sistema externo mantêm a grafia do sistema (ex.: Questor "Data Emissão").
- **Frase normal** em ajuda de campo, banners, erros, células de tabela e texto ao cliente. Overline continua em MAIÚSCULAS.
- Todos os rótulos num módulo único (`src/textos.js`, objeto `ROTULOS`, `rotulo(chave, vars)` para `{n}`), escritos já corretos; um teste (`node --test`) compara cada rótulo com `toTitleCasePtBR` ([../assets/templates/frontend/titlecase.js](../assets/templates/frontend/titlecase.js)). A função é só de verificação, nunca transforma texto em tempo de execução.
- Mensagem de erro para o usuário em português simples, com o que fazer ("Feche e abra a Central de novo; se continuar, avise o administrador."). Detalhe técnico só para admin.
- Plural sempre correto (`plural(n, 'cliente', 'clientes')`). Números em pt-BR (`toLocaleString('pt-BR')`), datas `dd/mm/aaaa`.

## 9. Checklist de publicação (governança)

Ferramenta nova só vai para produção com:
- [ ] tema claro e escuro equivalentes, contraste WCAG AA, foco visível em tudo (inclusive sobre a sidebar escura);
- [ ] navegação completa por teclado (gaveta fecha com Esc, modal prende o foco);
- [ ] os 5 viewports sem rolagem horizontal da página nem texto sobreposto;
- [ ] estados de carregando, erro e vazio em toda tela de dados;
- [ ] rótulos no módulo de textos com o teste de Title Case passando;
- [ ] "reduzir movimento" do Windows desliga as animações;
- [ ] especificação no formato CDM (ver [work-rules.md](work-rules.md)).
