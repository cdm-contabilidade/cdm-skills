"""Cria a base de uma ferramenta CDM (FastAPI + React/Vite, Design System CDM Ferramentas) sem sobrescrever arquivos.

Uso:
    python create_stack.py <pasta> --name "Nome da Ferramenta" --slug nome-curto --dept "Departamento" \
        --api-port 8030 --web-port 5190

Só cria o que falta (arquivo existente é mantido e listado como "kept"). Copia o index.css do
Design System e as logos oficiais da pasta assets da skill.
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
TEMPLATES = SKILL / "assets" / "templates"
BRAND = SKILL / "assets" / "brand"


def write_if_missing(root: Path, relative: str, content: str, crlf: bool = False) -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        print(f"kept    {relative}")
        return
    path.write_text(content, encoding="ascii" if crlf else "utf-8", newline="\r\n" if crlf else "\n")
    print(f"created {relative}")


def copy_if_missing(root: Path, source: Path, relative: str) -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        print(f"kept    {relative}")
        return
    shutil.copyfile(source, path)
    print(f"created {relative}")


def fill(template: str, values: dict[str, str]) -> str:
    for key, value in values.items():
        template = template.replace(f"__{key}__", value)
    return template


# ---------------------------------------------------------------- backend

APP_PY = '''"""API da __NAME__. Rotas sem prefixo: o Vite (dev), o desktop_entry.py (.exe) e o nginx (web) servem em /api."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import config

app = FastAPI(
    title=config.APP_NAME,
    version=config.APP_VERSION,
    docs_url=None if config.PRODUCTION else "/docs",
    redoc_url=None,
    openapi_url=None if config.PRODUCTION else "/openapi.json",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Content-Type", "X-Requested-With"],
)


@app.get("/")
@app.get("/health")
def health() -> dict[str, str]:
    """O app usa este retorno para saber se a porta já é dele."""
    return {"status": "ok", "app": config.APP_SLUG, "version": config.APP_VERSION}


@app.get("/status")
def status() -> dict:
    """Saúde das integrações para o rodapé da sidebar. Acrescente cada fonte externa aqui."""
    return {"integracoes": []}
'''

CONFIG_PY = '''"""Único lugar que lê o .env. Empacotado, o .env ao lado do .exe vale; em desenvolvimento, backend/.env."""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

EMPACOTADO = getattr(sys, "frozen", False)
PASTA_APP = Path(sys.executable).parent if EMPACOTADO else Path(__file__).resolve().parent
load_dotenv(PASTA_APP / ".env")

APP_NAME = "__NAME__"
APP_SLUG = "__SLUG__"
APP_VERSION = os.getenv("APP_VERSION", "0.1.0")
API_PORT = int(os.getenv("API_PORT", "__API_PORT__"))
PRODUCTION = os.getenv("APP_ENV", "development") == "production"
ALLOWED_ORIGINS = [
    o.strip()
    for o in os.getenv("ALLOWED_ORIGINS", "http://127.0.0.1:__WEB_PORT__,http://localhost:__WEB_PORT__").split(",")
    if o.strip()
]
PASTA_DADOS = Path(os.getenv("APP_DADOS", PASTA_APP / "dados"))
'''

TEST_HEALTH = '''from fastapi.testclient import TestClient

from app import app


def test_health_identifica_o_app():
    resposta = TestClient(app).get("/health")
    assert resposta.status_code == 200
    assert resposta.json()["app"] == "__SLUG__"
'''

BACKEND_ENV = '''# Modelo SEM valores reais. Copie para backend/.env e preencha. Nunca coloque senha ou hash aqui.
API_PORT=__API_PORT__
APP_ENV=development
ALLOWED_ORIGINS=http://127.0.0.1:__WEB_PORT__,http://localhost:__WEB_PORT__

# Fontes externas (somente leitura). Sem estas variaveis a funcionalidade fica desligada, sem derrubar o app.
# DATABASE_URI=postgresql://usuario:senha@host:5432/banco
# MYSQL_HOST=
# MYSQL_PORT=3306
# MYSQL_USER=
# MYSQL_PASS=
# MYSQL_DB=

# Pasta de dados mutaveis (SQLite, arquivos gerados). Padrao: dados\\ ao lado do app.
# APP_DADOS=
'''

# ---------------------------------------------------------------- frontend

PACKAGE_JSON = '''{
  "name": "__SLUG__-frontend",
  "private": true,
  "version": "0.1.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview",
    "test": "node --test \\"src/**/*.test.js\\""
  },
  "dependencies": {
    "@fontsource/jetbrains-mono": "^5.3.0",
    "@fontsource/nunito-sans": "^5.3.0",
    "lucide-react": "^1.80.0",
    "react": "^19.3.1",
    "react-dom": "^19.3.1",
    "react-router-dom": "^7.18.7"
  },
  "devDependencies": {
    "@tailwindcss/vite": "^4.3.5",
    "@vitejs/plugin-react": "^6.3.0",
    "tailwindcss": "^4.3.5",
    "vite": "^8.3.8"
  }
}
'''

VITE_CONFIG = '''import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

// Portas centralizadas (iguais ao iniciar.bat e ao backend/.env). O front chama /api; o proxy tira o prefixo.
// Assim o cookie de sessão é do mesmo site, como no .exe (desktop_entry.py) e na web (nginx).
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '')
  const webPort = Number(env.WEB_PORT || __WEB_PORT__)
  const apiPort = Number(env.API_PORT || __API_PORT__)
  return {
    plugins: [react(), tailwindcss()],
    server: {
      host: '127.0.0.1',
      port: webPort,
      strictPort: true,
      proxy: { '/api': { target: `http://127.0.0.1:${apiPort}`, rewrite: (p) => p.replace(/^\\/api/, '') } },
    },
  }
})
'''

INDEX_HTML = '''<!doctype html>
<html lang="pt-BR">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <meta name="theme-color" content="#1A2C52" />
    <link rel="icon" type="image/svg+xml" href="/favicon.svg" />
    <title>__NAME__ · CDM</title>
    <script>
      // Tema antes do React (sem piscar): preferência salva > preferência do sistema.
      try {
        var t = localStorage.getItem('__SLUG__-tema')
        if (t !== 'light' && t !== 'dark') t = matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'
        document.documentElement.dataset.theme = t
      } catch (e) {}
    </script>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.jsx"></script>
  </body>
</html>
'''

MAIN_JSX = '''import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'
import '@fontsource/nunito-sans/400.css'
import '@fontsource/nunito-sans/600.css'
import '@fontsource/nunito-sans/700.css'
import '@fontsource/jetbrains-mono/400.css'
import './index.css'
import App from './App.jsx'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <BrowserRouter>
      <App />
    </BrowserRouter>
  </StrictMode>,
)
'''

API_JS = '''// Único lugar que conhece a URL da API. Componentes nunca usam localhost.
const BASE = (import.meta.env.VITE_API_URL || '/api').replace(/\\/$/, '')

const MSG_SEM_API = 'Não foi possível falar com o servidor. Feche e abra a ferramenta de novo; se continuar, avise o administrador.'
const MSG_SEM_FONTE = 'Não foi possível consultar a fonte de dados (VPN?). Tente de novo em instantes.'

/** `message` é para o usuário; `tecnico` só aparece para o administrador. */
export class ErroApi extends Error {
  constructor(mensagem, status, tecnico = null) {
    super(mensagem)
    this.status = status
    this.tecnico = tecnico
  }
}

export async function api(caminho, { method = 'GET', body, signal } = {}) {
  let resposta
  try {
    resposta = await fetch(`${BASE}${caminho}`, {
      method,
      signal,
      credentials: 'include',
      headers: {
        ...(method !== 'GET' ? { 'X-Requested-With': 'cdm' } : {}),
        ...(body ? { 'Content-Type': 'application/json' } : {}),
      },
      body: body ? JSON.stringify(body) : undefined,
    })
  } catch (e) {
    if (e?.name === 'AbortError') throw e
    throw new ErroApi(MSG_SEM_API, 0, String(e?.message || e))
  }
  const dados = await resposta.json().catch(() => null)
  if (!resposta.ok) {
    const detalhe = typeof dados?.detail === 'string' ? dados.detail : `Erro ${resposta.status}`
    if (resposta.status === 503) throw new ErroApi(MSG_SEM_FONTE, 503, detalhe)
    if (resposta.status === 403) throw new ErroApi('Você não tem permissão para isso.', 403)
    throw new ErroApi(detalhe, resposta.status)
  }
  return dados
}
'''

LIB_JS = '''import { useCallback, useEffect, useState } from 'react'
import { api } from './api.js'

const CHAVE_TEMA = '__SLUG__-tema'

export const temaAtual = () => (document.documentElement.dataset.theme === 'dark' ? 'dark' : 'light')

export function aplicarTema(tema) {
  document.documentElement.dataset.theme = tema
  try {
    localStorage.setItem(CHAVE_TEMA, tema)
  } catch {
    /* navegação privada: vale só para esta aba */
  }
}

export function lerPreferencia(chave, padrao) {
  try {
    const v = localStorage.getItem(chave)
    return v === null ? padrao : JSON.parse(v)
  } catch {
    return padrao
  }
}

export function salvarPreferencia(chave, valor) {
  try {
    localStorage.setItem(chave, JSON.stringify(valor))
  } catch {
    /* ignora */
  }
}

export const num = (n) => (n ?? 0).toLocaleString('pt-BR')
export const plural = (n, um, varios) => `${num(n)} ${n === 1 ? um : varios}`

/** Busca com estados (dados, erro, carregando) e recarga opcional por intervalo. */
export function useApi(caminho, { intervalo = null } = {}) {
  const [estado, setEstado] = useState({ dados: null, erro: null, carregando: true })
  const recarregar = useCallback(async () => {
    setEstado((e) => ({ ...e, carregando: true }))
    try {
      setEstado({ dados: await api(caminho), erro: null, carregando: false })
    } catch (erro) {
      setEstado((e) => ({ ...e, erro, carregando: false }))
    }
  }, [caminho])
  useEffect(() => {
    recarregar()
    if (!intervalo) return undefined
    const id = setInterval(recarregar, intervalo)
    return () => clearInterval(id)
  }, [recarregar, intervalo])
  return { ...estado, recarregar }
}
'''

TEXTOS_JS = '''// Rótulos de interface em Title Case pt-BR, escritos já corretos. textos.test.js confere cada um.
// Frases (ajuda, banners, erros) não entram aqui. Valores com {n} são modelos: rotulo(chave, { n }).

export const ROTULOS = {
  app: '__NAME__',
  departamento: '__DEPT__',
  grupoOperacao: 'Operação',
  painel: 'Painel',
  pularConteudo: 'Pular para o Conteúdo',
  abrirMenu: 'Abrir Menu',
  recolherMenu: 'Recolher Menu',
  expandirMenu: 'Expandir Menu',
  usarTemaEscuro: 'Usar Tema Escuro',
  usarTemaClaro: 'Usar Tema Claro',
  tentarDeNovo: 'Tentar de Novo',
}

export function rotulo(chave, vars = {}) {
  const base = ROTULOS[chave] ?? chave
  return base.replace(/\\{(\\w+)\\}/g, (_, k) => (vars[k] ?? `{${k}}`))
}

// ---------- Verificação (usada só nos testes) ----------
export const MINUSCULAS = new Set(['a', 'o', 'as', 'os', 'à', 'ao', 'aos', 'de', 'da', 'do', 'das', 'dos', 'e', 'em', 'na', 'no',
  'nas', 'nos', 'para', 'por', 'pela', 'pelo', 'com', 'sem', 'até', 'ou', 'como'])
export const SIGLAS = new Set(['CDM', 'CRM', 'PDF', 'CSV', 'ZIP', 'API', 'CNPJ', 'CPF', 'DP', 'TI'])

/** Title Case pt-BR: maiúscula nas palavras principais; artigos/preposições curtas minúsculas (exceto a 1ª);
 *  siglas, números e marcadores intactos; em palavras com hífen só a 1ª parte muda; após "(" recomeça maiúscula. */
export function toTitleCasePtBR(texto) {
  let primeira = true
  return texto.split(' ').map((bruta) => {
    const [, antes, palavra, depois] = bruta.match(/^([^\\p{L}\\d{]*)(.*?)([^\\p{L}\\d}]*)$/u)
    if (!palavra || /^[\\d{]/.test(palavra) || SIGLAS.has(palavra)) {
      if (palavra) primeira = false
      return bruta
    }
    const [cabeca, ...resto] = palavra.split('-')
    const minuscula = cabeca.toLowerCase()
    const nova = !primeira && !antes.includes('(') && MINUSCULAS.has(minuscula)
      ? minuscula
      : minuscula.charAt(0).toUpperCase() + minuscula.slice(1)
    primeira = false
    return antes + [nova, ...resto].join('-') + depois
  }).join(' ')
}
'''

TEXTOS_TEST = '''import assert from 'node:assert/strict'
import { test } from 'node:test'
import { ROTULOS, toTitleCasePtBR } from './textos.js'

test('todo rótulo está em Title Case pt-BR', () => {
  const errados = Object.entries(ROTULOS).filter(([, t]) => t !== toTitleCasePtBR(t))
  assert.deepEqual(errados.map(([k, t]) => `${k}: "${t}" → "${toTitleCasePtBR(t)}"`), [])
})

test('regra de exemplo', () => {
  assert.equal(toTitleCasePtBR('avançar para lote de clientes'), 'Avançar para Lote de Clientes')
  assert.equal(toTitleCasePtBR('Baixar ZIP'), 'Baixar ZIP')
})
'''

APP_SHELL = '''import { useEffect, useState } from 'react'
import { NavLink, useLocation } from 'react-router-dom'
import { ChevronRight, ChevronsLeft, ChevronsRight, LayoutDashboard, Menu, Moon, Sun } from 'lucide-react'
import logo from '../assets/logo-cdm-75-branca.png'
import padrao from '../assets/padrao-sidebar.png'
import { aplicarTema, lerPreferencia, salvarPreferencia, temaAtual } from '../lib.js'
import { ROTULOS } from '../textos.js'

// Navegação em grupos. Acrescente as rotas da ferramenta aqui (rótulos em textos.js).
const NAV = [
  { grupo: ROTULOS.grupoOperacao },
  { para: '/', rotulo: ROTULOS.painel, icone: LayoutDashboard, ativo: (p) => p === '/' },
]

export default function AppShell({ trilha, children }) {
  const [recolhida, setRecolhida] = useState(() => lerPreferencia('__SLUG__-sidebar-recolhida', false))
  const [gaveta, setGaveta] = useState(false)
  const [tema, setTema] = useState(temaAtual)
  const local = useLocation()

  useEffect(() => setGaveta(false), [local.pathname])
  useEffect(() => salvarPreferencia('__SLUG__-sidebar-recolhida', recolhida), [recolhida])
  useEffect(() => {
    if (!gaveta) return undefined
    const esc = (e) => e.key === 'Escape' && setGaveta(false)
    document.addEventListener('keydown', esc)
    return () => document.removeEventListener('keydown', esc)
  }, [gaveta])

  const proximoTema = tema === 'dark' ? 'light' : 'dark'
  const atual = trilha[trilha.length - 1]

  return (
    <div className={`cdm-shell${recolhida ? ' is-collapsed' : ''}${gaveta ? ' is-drawer-open' : ''}`}>
      <a href="#conteudo" className="sr-only-foco cdm-btn cdm-btn--primary" style={{ position: 'absolute', zIndex: 60, left: 8, top: 8 }}>
        {ROTULOS.pularConteudo}
      </a>
      <aside className="cdm-sidebar" id="menu-principal" aria-label="Menu principal">
        <div className="cdm-sidebar__pattern" style={{ backgroundImage: `url(${padrao})` }} />
        <div className="cdm-sidebar__brand">
          <img src={logo} alt="CDM Contabilidade 75 anos" />
          <div className="cdm-sidebar__app">
            {ROTULOS.app}
            <small>{ROTULOS.departamento}</small>
          </div>
        </div>
        <nav className="cdm-nav">
          {NAV.map((n, i) => {
            if (n.grupo) return <div key={i} className="cdm-nav__group">{n.grupo}</div>
            const Icone = n.icone
            return (
              <NavLink key={i} to={n.para} className="cdm-nav__item" title={n.rotulo}
                aria-current={n.ativo(local.pathname) ? 'page' : undefined} aria-label={recolhida ? n.rotulo : undefined}>
                <Icone aria-hidden="true" />
                <span className="cdm-nav__label">{n.rotulo}</span>
              </NavLink>
            )
          })}
        </nav>
        <button type="button" className="cdm-sidebar__toggle cdm-sidebar__toggle--desktop" onClick={() => setRecolhida(!recolhida)}
          aria-expanded={!recolhida} aria-controls="menu-principal" aria-label={recolhida ? ROTULOS.expandirMenu : ROTULOS.recolherMenu}>
          {recolhida ? <ChevronsRight aria-hidden="true" /> : <ChevronsLeft aria-hidden="true" />}
          <span className="txt">{ROTULOS.recolherMenu}</span>
        </button>
      </aside>
      {gaveta && <div className="cdm-drawer-scrim" onClick={() => setGaveta(false)} aria-hidden="true" />}
      <div className="cdm-body cdm-enter" key={local.pathname} id="conteudo">
        <header className="cdm-topbar">
          <div className="flex items-center gap-2 min-w-0">
            <button type="button" className="cdm-btn cdm-btn--ghost cdm-btn--icon cdm-menu-btn" aria-label={ROTULOS.abrirMenu}
              aria-controls="menu-principal" aria-expanded={gaveta} onClick={() => setGaveta(true)}>
              <Menu aria-hidden="true" />
            </button>
            <nav className="cdm-crumbs" aria-label="Trilha">
              {trilha.slice(0, -1).map((t) => (
                <span key={t} className="inline-flex items-center gap-1.5">{t}<ChevronRight aria-hidden="true" /></span>
              ))}
              <b aria-current="page">{atual}</b>
            </nav>
          </div>
          <div className="cdm-user">
            <button type="button" className="cdm-btn cdm-btn--ghost cdm-btn--icon"
              aria-label={proximoTema === 'dark' ? ROTULOS.usarTemaEscuro : ROTULOS.usarTemaClaro}
              onClick={() => { aplicarTema(proximoTema); setTema(proximoTema) }}>
              {tema === 'dark' ? <Sun aria-hidden="true" /> : <Moon aria-hidden="true" />}
            </button>
          </div>
        </header>
        <main className="cdm-main">{children}</main>
      </div>
    </div>
  )
}
'''

APP_JSX = '''import { Route, Routes } from 'react-router-dom'
import { Inbox } from 'lucide-react'
import AppShell from './components/AppShell.jsx'
import { ROTULOS } from './textos.js'

function Painel() {
  return (
    <AppShell trilha={[ROTULOS.app, ROTULOS.painel]}>
      <div className="cdm-pagetitle">
        <span className="cdm-pagetitle__eyebrow">{ROTULOS.departamento}</span>
        <h1>{ROTULOS.painel}</h1>
      </div>
      <section className="cdm-card">
        <div className="cdm-empty">
          <span className="cdm-empty__mark"><Inbox aria-hidden="true" /></span>
          <h3>Base Pronta</h3>
          <p>Acrescente as telas da ferramenta em src/pages e os rótulos em src/textos.js.</p>
        </div>
      </section>
    </AppShell>
  )
}

export default function App() {
  return (
    <Routes>
      <Route path="*" element={<Painel />} />
    </Routes>
  )
}
'''

# ---------------------------------------------------------------- raiz (Windows)

INICIAR_BAT = r'''@echo off
setlocal
cd /d "%~dp0"
title __NAME_ASCII__

rem Portas centralizadas: iguais ao backend\.env e ao frontend\vite.config.js
set "API_PORT=__API_PORT__"
set "WEB_PORT=__WEB_PORT__"
set "PYTHON=%~dp0backend\venv\Scripts\python.exe"

rem --- Portas livres? So avisa, nunca encerra processos ---
for %%P in (%API_PORT% %WEB_PORT%) do (
  netstat -ano | findstr /R /C:":%%P .*LISTENING" >nul
  if not errorlevel 1 (
    echo A porta %%P ja esta em uso. Processo:
    for /f "tokens=5" %%I in ('netstat -ano ^| findstr /R /C:":%%P .*LISTENING"') do tasklist /FI "PID eq %%I" /NH
    echo Feche a ferramenta que ja esta aberta ^(ou o programa acima^) e rode de novo.
    pause
    exit /b 1
  )
)

rem --- Backend: ambiente virtual e dependencias ---
if not exist "%PYTHON%" (
  echo Criando ambiente virtual do backend...
  py -3 -m venv "%~dp0backend\venv" || python -m venv "%~dp0backend\venv"
  if not exist "%PYTHON%" ( echo Falha ao criar o ambiente Python. Instale o Python 3.11+. & pause & exit /b 1 )
  "%PYTHON%" -m pip install -r "%~dp0backend\requirements.txt"
  if errorlevel 1 ( echo Falha ao instalar as dependencias Python. & pause & exit /b 1 )
) else (
  "%PYTHON%" -c "import fastapi, uvicorn, dotenv" 2>nul || "%PYTHON%" -m pip install -r "%~dp0backend\requirements.txt"
)
if not exist "%~dp0backend\.env" echo Aviso: copie backend\.env.example para backend\.env e preencha as conexoes.

rem --- Frontend: dependencias npm ---
if not exist "%~dp0frontend\node_modules" (
  echo Instalando dependencias do frontend...
  call npm --prefix "%~dp0frontend" install
  if errorlevel 1 ( echo Falha ao instalar as dependencias npm. Instale o Node.js 20+. & pause & exit /b 1 )
)

rem Janelas criadas fora da arvore deste .bat: com "start" elas fechavam junto quando o .bat terminava.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\abrir_janela.ps1" -Parte api -ApiPort %API_PORT% -WebPort %WEB_PORT% -Titulo "__NAME_ASCII__"
if errorlevel 1 ( echo Falha ao abrir a janela da API. & pause & exit /b 1 )
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\abrir_janela.ps1" -Parte web -ApiPort %API_PORT% -WebPort %WEB_PORT% -Titulo "__NAME_ASCII__"
if errorlevel 1 ( echo Falha ao abrir a janela da tela. & pause & exit /b 1 )

echo Aguardando a API e a tela responderem...
powershell -NoProfile -Command "$end=(Get-Date).AddSeconds(60); $api=$false; do { try { Invoke-WebRequest -UseBasicParsing 'http://127.0.0.1:%API_PORT%/health' -TimeoutSec 2 | Out-Null; $api=$true; Invoke-WebRequest -UseBasicParsing 'http://127.0.0.1:%WEB_PORT%' -TimeoutSec 2 | Out-Null; Start-Process 'http://127.0.0.1:%WEB_PORT%'; exit 0 } catch { Start-Sleep -Milliseconds 700 } } while ((Get-Date) -lt $end); if ($api) { exit 2 } else { exit 1 }"
if errorlevel 2 ( echo A API respondeu, mas a tela nao abriu na porta %WEB_PORT%. Veja a janela Web. & pause & exit /b 1 )
if errorlevel 1 ( echo A API nao respondeu na porta %API_PORT%. Veja a janela API. & pause & exit /b 1 )

echo Aberto no navegador: http://127.0.0.1:%WEB_PORT%
echo Para encerrar, feche as janelas API e Web.
endlocal
'''

ABRIR_JANELA_PS1 = r'''# Abre a janela da API ou da tela pelo Windows (WMI), fora da arvore de processos do iniciar.bat.
# Motivo: janelas abertas com "start" sao filhas do .bat; com duplo clique o .bat roda em "cmd /c"
# e, ao terminar, o Windows fecha tudo o que ele abriu (API e tela caiam junto).
param(
    [Parameter(Mandatory)][ValidateSet("api", "web")][string]$Parte,
    [Parameter(Mandatory)][int]$ApiPort,
    [Parameter(Mandatory)][int]$WebPort,
    [string]$Titulo = "Ferramenta CDM"
)
$ErrorActionPreference = "Stop"
$raiz = Split-Path -Parent $PSScriptRoot
if ($Parte -eq "api") {
    $pasta = Join-Path $raiz "backend"
    $python = Join-Path $pasta "venv\Scripts\python.exe"
    $comando = "cmd.exe /k title $Titulo - API $ApiPort & `"$python`" -m uvicorn app:app --reload --host 127.0.0.1 --port $ApiPort"
} else {
    $pasta = Join-Path $raiz "frontend"
    $comando = "cmd.exe /k title $Titulo - Web $WebPort & npm run dev -- --host 127.0.0.1 --port $WebPort --strictPort"
}
$r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = $comando; CurrentDirectory = $pasta }
if ($r.ReturnValue -ne 0) { Write-Host "Windows recusou abrir a janela ($Parte): codigo $($r.ReturnValue)"; exit 1 }
'''

DESKTOP_ENTRY = '''"""Ponto de entrada do executável: API em /api e tela (frontend/dist) na raiz, na mesma porta; abre o navegador."""

import os
import socket
import sys
import threading
import time
import webbrowser
from pathlib import Path

import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

# O executável vai para usuários: /docs e /openapi.json fechados (APP_ENV=development no .env reabre).
os.environ.setdefault("APP_ENV", "production")

ROOT = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / "backend"))

import config  # noqa: E402
from app import app as api  # noqa: E402

servidor = FastAPI(title=config.APP_NAME, docs_url=None, redoc_url=None, openapi_url=None)
servidor.mount("/api", api)
FRONTEND = ROOT / "frontend" / "dist"
if FRONTEND.exists():
    servidor.mount("/", StaticFiles(directory=FRONTEND, html=True), name="frontend")


def _porta_em_uso(porta: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as teste:
        return teste.connect_ex(("127.0.0.1", porta)) == 0


def _abrir_quando_responder(porta: int) -> None:
    for _ in range(60):
        if _porta_em_uso(porta):
            webbrowser.open(f"http://127.0.0.1:{porta}")
            return
        time.sleep(0.5)


def main() -> None:
    porta = config.API_PORT
    if _porta_em_uso(porta):
        # Provavelmente a ferramenta já está aberta: só abre o navegador.
        print(f"A porta {porta} já está em uso. Abrindo o navegador.")
        webbrowser.open(f"http://127.0.0.1:{porta}")
        return
    print(f"{config.APP_NAME} {config.APP_VERSION} em http://127.0.0.1:{porta}")
    print(f"Configuração lida de: {config.PASTA_APP / '.env'}")
    print("Mantenha esta janela aberta enquanto usar. Feche-a para encerrar.")
    threading.Thread(target=_abrir_quando_responder, args=(porta,), daemon=True).start()
    uvicorn.run(servidor, host="127.0.0.1", port=porta, log_level="warning")


if __name__ == "__main__":
    main()
'''

BUILD_PS1 = '''# Gera dist\\__SLUG__\\ (executável + .env.example + LEIA-ME) e o .zip. Nenhum segredo vai embutido.
$ErrorActionPreference = "Continue"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$nome = "__EXE__"
$python = Join-Path $root "backend\\venv\\Scripts\\python.exe"
function Falhou($etapa) { Write-Host "Falhou: $etapa" -ForegroundColor Red; exit 1 }

if (-not (Test-Path -LiteralPath $python)) {
    py -3 -m venv (Join-Path $root "backend\\venv")
    if ($LASTEXITCODE -ne 0) { Falhou "criar o ambiente Python" }
}
& $python -m pip install -q -r (Join-Path $root "backend\\requirements.txt") pyinstaller
if ($LASTEXITCODE -ne 0) { Falhou "instalar dependencias Python" }

if (-not (Test-Path -LiteralPath (Join-Path $root "frontend\\node_modules"))) {
    & npm --prefix (Join-Path $root "frontend") install
    if ($LASTEXITCODE -ne 0) { Falhou "instalar dependencias npm" }
}
$env:VITE_API_URL = "/api"
& npm --prefix (Join-Path $root "frontend") run build
if ($LASTEXITCODE -ne 0) { Falhou "build do frontend" }

& $python -m PyInstaller --noconfirm --clean --onefile --name $nome `
    --distpath (Join-Path $root "dist\\pyinstaller") --workpath (Join-Path $root "build") --specpath (Join-Path $root "build") `
    --paths (Join-Path $root "backend") `
    --add-data ((Join-Path $root "frontend\\dist") + ";frontend/dist") `
    --collect-submodules uvicorn `
    (Join-Path $root "desktop_entry.py")
if ($LASTEXITCODE -ne 0) { Falhou "PyInstaller" }

$pacote = Join-Path $root "dist\\$nome"
if (Test-Path -LiteralPath $pacote) { Remove-Item -Recurse -Force $pacote }
New-Item -ItemType Directory -Force $pacote | Out-Null
Copy-Item (Join-Path $root "dist\\pyinstaller\\$nome.exe") $pacote
Copy-Item (Join-Path $root "backend\\.env.example") (Join-Path $pacote ".env.example")
if (Test-Path -LiteralPath (Join-Path $root "LEIA-ME.txt")) { Copy-Item (Join-Path $root "LEIA-ME.txt") $pacote }
Compress-Archive -Path "$pacote\\*" -DestinationPath (Join-Path $root "dist\\$nome.zip") -Force
Write-Host "Pronto: dist\\$nome.zip" -ForegroundColor Green
'''

GITIGNORE = '''# segredos e dados locais
.env
backend/dados/
*.db
*.sqlite3
# ambientes e builds
backend/venv/
__pycache__/
.pytest_cache/
frontend/node_modules/
frontend/dist/
build/
dist/
'''

README = '''# __NAME__

__DEPT__ · ferramenta interna CDM (FastAPI + React/Vite, Design System CDM Ferramentas).

## Rodar (Windows)

Clique duas vezes em `iniciar.bat`: prepara `backend\\venv` e `frontend\\node_modules` se faltarem, sobe a API em
http://127.0.0.1:__API_PORT__ e a tela em http://127.0.0.1:__WEB_PORT__ e abre o navegador quando as duas responderem.

Configuração: copie `backend\\.env.example` para `backend\\.env` e preencha. Nunca coloque senha no `.env.example`.

## Testes

```
cd backend && venv\\Scripts\\pip install -r requirements-dev.txt && venv\\Scripts\\python -m pytest -q
cd frontend && npm test && npm run build
```

## Executável

`powershell -ExecutionPolicy Bypass -File build_windows.ps1` gera `dist\\__EXE__.zip` (API em `/api` e tela na mesma porta, __API_PORT__).
O `.env` fica ao lado do `.exe`; nenhum segredo vai embutido.
'''


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("target", type=Path)
    parser.add_argument("--name", default="Ferramenta CDM", help="Nome exibido (Title Case)")
    parser.add_argument("--slug", default="ferramenta-cdm", help="Identificador curto, sem espaços")
    parser.add_argument("--dept", default="CDM Contabilidade", help="Departamento exibido na sidebar")
    parser.add_argument("--exe", default=None, help="Nome do executável (padrão: nome sem espaços)")
    parser.add_argument("--api-port", default="8030")
    parser.add_argument("--web-port", default="5190")
    args = parser.parse_args()

    root = args.target.resolve()
    exe = args.exe or "".join(p.capitalize() for p in args.slug.replace("_", "-").split("-"))
    ascii_name = args.name.encode("ascii", "ignore").decode() or args.slug
    values = {
        "NAME": args.name, "NAME_ASCII": ascii_name, "SLUG": args.slug, "DEPT": args.dept, "EXE": exe,
        "API_PORT": args.api_port, "WEB_PORT": args.web_port,
    }

    files = {
        "backend/app.py": APP_PY,
        "backend/config.py": CONFIG_PY,
        "backend/requirements.txt": "fastapi>=0.115,<1.0\nuvicorn[standard]>=0.30,<1.0\npython-dotenv>=1.0,<2.0\n",
        "backend/requirements-dev.txt": "-r requirements.txt\npytest>=8.0\nhttpx>=0.27\n",
        "backend/.env.example": BACKEND_ENV,
        "backend/tests/__init__.py": "",
        "backend/tests/test_health.py": TEST_HEALTH,
        "backend/conftest.py": "import sys\nfrom pathlib import Path\n\nsys.path.insert(0, str(Path(__file__).resolve().parent))\n",
        "frontend/package.json": PACKAGE_JSON,
        "frontend/vite.config.js": VITE_CONFIG,
        "frontend/index.html": INDEX_HTML,
        "frontend/.env.example": "# Portas (iguais ao iniciar.bat). VITE_API_URL so muda em casos especiais: o padrao /api usa o proxy.\nWEB_PORT=__WEB_PORT__\nAPI_PORT=__API_PORT__\n",
        "frontend/src/main.jsx": MAIN_JSX,
        "frontend/src/App.jsx": APP_JSX,
        "frontend/src/api.js": API_JS,
        "frontend/src/lib.js": LIB_JS,
        "frontend/src/textos.js": TEXTOS_JS,
        "frontend/src/textos.test.js": TEXTOS_TEST,
        "frontend/src/components/AppShell.jsx": APP_SHELL,
        "desktop_entry.py": DESKTOP_ENTRY,
        "build_windows.ps1": BUILD_PS1,
        ".gitignore": GITIGNORE,
        "README.md": README,
    }
    for relative, content in files.items():
        write_if_missing(root, relative, fill(content, values))
    write_if_missing(root, "iniciar.bat", fill(INICIAR_BAT, values), crlf=True)
    write_if_missing(root, "scripts/abrir_janela.ps1", ABRIR_JANELA_PS1, crlf=True)

    copy_if_missing(root, TEMPLATES / "frontend" / "index.css", "frontend/src/index.css")
    copy_if_missing(root, BRAND / "favicon.svg", "frontend/public/favicon.svg")
    for logo in ("logo-cdm-75-branca.png", "padrao-sidebar.png", "logo-color.png"):
        copy_if_missing(root, BRAND / logo, f"frontend/src/assets/{logo}")

    print(f"\nBase pronta em {root}")
    print("Próximos passos: iniciar.bat; registrar as portas em references/windows-packaging.md da skill.")


if __name__ == "__main__":
    main()
