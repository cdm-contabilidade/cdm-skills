# Inicialização e empacotamento Windows

Consolidado de `sentimento_cdm` (onedir + instalador), Raio-X do DP (onefile + zip) e Central (onefile + `.spec`).

## Portas registradas

Cada ferramenta tem portas próprias para rodarem juntas. Consulte e acrescente aqui ao criar uma nova.

| Ferramenta | API | Web (dev) |
|---|---|---|
| Raio-X do DP (`dashboard_analitico_dp_v2`) | 8000 | 5173 |
| Sentimento do Cliente (`sentimento_cdm`) | 8010 | 5173 |
| Central de Extração e Emissão DP | 8020 | 5180 |
| Próxima ferramenta | 8030 | 5190 |

Portas ficam em um lugar por lado: topo do `iniciar.bat`, `backend/.env` (`API_PORT`) e `vite.config.js` (padrão + `loadEnv`).

## `iniciar.bat` (desenvolvimento)

1. `cd /d "%~dp0"`, `title <Ferramenta>`, portas em `set` no topo.
2. **Porta ocupada:** verificar com `netstat`, mostrar o processo (`tasklist /FI "PID eq …"`) e pedir para fechar. **Nunca** matar processos de forma ampla. Se quem ocupa a porta é o próprio app (`/health` devolve o `app` dele), só abrir o navegador.
3. Criar `backend\venv` se faltar (`py -3 -m venv`, com `python -m venv` de reserva), instalar `requirements.txt`; se o venv existe, testar os imports e instalar só se faltar algo.
4. Avisar se `backend\.env` não existe (copiar do `.env.example`).
5. `npm install` se `frontend\node_modules` faltar.
6. Subir API e Vite em janelas separadas com títulos claros ("<App> - API 8020", "<App> - Web 5180"), API com `--host 127.0.0.1`, Vite com `--strictPort`. **Não use `start`**: as janelas viram filhas do `.bat` e, no duplo clique (o `.bat` roda em `cmd /c`), fecham junto quando ele termina. Abra pelo `scripts\abrir_janela.ps1` (WMI `Win32_Process.Create`), que cria as janelas fora da árvore do `.bat`.
7. Esperar a API **e** a tela responderem (PowerShell, até 60 s) e só então abrir o navegador; se falhar, dizer qual das duas e em qual janela olhar.
8. Explicar como encerrar.

**Cuidados no `.bat`** (bugs reais): arquivo em **ASCII puro com CRLF**; nunca `(` ou `)` sem escape (`^(` `^)`) em `echo` dentro de bloco `( … )`, senão "foi inesperado neste momento"; verificação longa em PowerShell vai para `scripts\*.ps1`, não numa linha do `.bat`. Para reiniciar depois de mudar código, ofereça `reiniciar.bat` que usa `scripts\parar.ps1` para fechar **só** os processos deste projeto (pelo Python do venv e pela porta), com `-Listar` para mostrar antes.

## Executável

### `desktop_entry.py`
- `ROOT = Path(getattr(sys, "_MEIPASS", Path(__file__).parent))`; põe `backend` no `sys.path`; importa `app`.
- Servidor novo: `servidor.mount("/api", app)` e `servidor.mount("/", StaticFiles(directory=frontend/dist, html=True))`. API e tela na mesma porta.
- `127.0.0.1`, nunca `localhost`. Porta fixa da ferramenta (configurável por variável) ou a primeira livre de uma faixa; se a porta já é do próprio app (via `/api/health`), só abre o navegador.
- Abre o navegador só depois de a porta responder.
- **Instância única** (`CreateMutexW`) quando o app agenda tarefas ou escreve em banco.
- Sem configuração: cria `.env` modelo ao lado do `.exe`, explica em português o que preencher e espera Enter.
- Edição rápida do console desligada (um clique pausava o programa); log em arquivo ao lado do `.exe`; `--diagnostico` grava `diagnostico.txt`; com `--noconsole`, proteger contra `sys.stdout is None`.

### Configuração e dados
- `config.py` acha a pasta do app: ao lado do `.exe` quando empacotado, `backend\` em desenvolvimento.
- **`.env` ao lado do `.exe` tem prioridade.** O padrão é **não embutir segredo**. Embutir o `.env` só por opção explícita (`-IncluirEnv` / versão "com acesso"), avisando que quem recebe o `.exe` consegue extrair as senhas, e conferindo antes se as chaves obrigatórias estão preenchidas. A janela diz de onde leu a configuração.
- Dados mutáveis (SQLite, PDFs, simulações) em `dados\` ao lado do `.exe` (ou variável de ambiente), com backup automático diário (últimos 30). Nada mutável dentro do pacote.
- Arquivos de regra JSON embutidos com `--add-data`; uma cópia ao lado do `.exe` vence a embutida.

### Build (`build_windows.ps1` ou `build_exe.bat`)
1. Criar/usar `backend\venv`, instalar requisitos + `pyinstaller`.
2. `npm install` se faltar; `VITE_API_URL=/api` e `npm run build`.
3. PyInstaller com `--paths backend`, `--add-data "frontend\dist;frontend/dist"`, os JSON de regra, `--collect-submodules uvicorn`, `--collect-all` para drivers (`psycopg`, `psycopg_binary`, `pymysql`, libs nativas), `--icon` do produto. Arquivos temporários em `build\`.
4. Funções `Falhou "<etapa>"` com mensagem e `exit 1` em cada passo.
5. Montar a pasta de entrega e o `.zip`.

### Formato de entrega
| Situação | Formato |
|---|---|
| Uso por poucas pessoas, abre de vez em quando | `--onefile` + `.zip` com `.exe`, `.env.example`, `LEIA-ME.txt` e um `.bat` de abrir |
| Muitas máquinas, abre todo dia, precisa ser estável | `--onedir` + `Instalar.bat` que copia para `%LOCALAPPDATA%\<App>`, cria atalhos (normal e diagnóstico) e troca a versão anterior. Zip com só `Instalar.bat` + `LEIA-ME.txt` na raiz e o programa em `arquivos\`; o instalador recusa rodar de dentro do zip/Temp (erro "Failed to load Python DLL") |
| Programa pequeno auxiliar | `--onefile` que se instala sozinho em `%LOCALAPPDATA%` ao ser aberto do Downloads |

`LEIA-ME.txt` em português simples: como abrir, o que configurar, requisitos (Windows 10/11, rede/VPN), aviso do SmartScreen ("Mais informações" > "Executar assim mesmo"), onde ficam os dados e o cuidado com dados pessoais.

Versão do app (`APP_VERSION`) gravada no build e devolvida em `/health`.

## Ordem de verificação

`npm run build` → `python -c "import app"` dentro de `backend` → build → abrir o `.exe` → `/api/health` → abrir a página → uma chamada real da API → testar numa máquina **sem Python instalado**. Não prometa um `.exe` que não foi gerado e aberto.
