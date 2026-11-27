# Marca CDM

Use quando o produto for da CDM ou quando nenhuma outra marca tiver sido definida. Nunca substitua uma marca fornecida pelo usuário. Tokens e componentes estão em [design-system.md](design-system.md).

## Paleta e papéis

| Cor | Hex | Papel |
|---|---|---|
| Vinho | `#71211A` | Identidade CDM, eyebrow, marcador institucional, criticidade institucional |
| Navy | `#1A2C52` | Shell (sidebar), áreas institucionais |
| Azul | `#1A4E85` | Ação, foco, informação operacional |
| Dourado | `#EBAA35` | Item ativo, atenção, proximidade de limite, carregador |
| Tijolo | `#9C3D3B` | Vinho suave de apoio |
| Preto CDM | `#1D1D1B` | Texto |

Verde e vermelho são **semânticos** (sucesso/erro), nunca identidade. No tema escuro a sidebar vira grafite (`#1c1c1c`), não navy.

## Arquivos oficiais ([../assets/brand](../assets/brand))

| Arquivo | Quando usar |
|---|---|
| `logo-cdm-75-branca.png` | **Padrão atual** sobre a sidebar navy/grafite e cabeçalhos escuros (selo "CDM 75 anos"). `alt="CDM Contabilidade 75 anos"` |
| `logo-white.png` | Logo branca sem o selo de 75 anos (legado; superfícies escuras) |
| `logo-color.png` | Superfícies claras (login em fundo claro, documentos) |
| `padrao-sidebar.png` | Textura geométrica sobre a sidebar (`.cdm-sidebar__pattern`, baixa opacidade) |
| `favicon.svg` | Aba do navegador. Nunca como logo principal |

Regras: `object-fit: contain`, altura controlada (40 px na sidebar; 28 px recolhida), proporção preservada, `alt` descritivo. Não recriar a logo com texto, não distorcer, não usar variante escura sobre fundo escuro. Ícone próprio de produto pode ficar **ao lado** da logo CDM, nunca no lugar dela.

## Ícone de produto

Quando o produto tiver ícone próprio: SVG-mestre em `assets/icone/` sobre o navy CDM, traço claro e detalhe dourado. Dele saem `frontend/public/favicon.svg`, `icone-32.png`, `icone-180.png` e o `.ico` (16 a 256 px) usado no `--icon` do PyInstaller. Para mudar o desenho, edite o SVG e gere de novo os PNG e o `.ico`.

## PDF ao cliente

Ver [pdf-reports.md](pdf-reports.md): A4 paisagem, faixa navy `#0B2A4A`, vermelho `#C62828` para prazo, Helvetica.
