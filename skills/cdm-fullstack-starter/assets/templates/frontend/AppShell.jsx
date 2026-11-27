import { createContext, useContext, useEffect, useState } from 'react'
import { NavLink, useLocation } from 'react-router-dom'
import {
  CalendarClock, ChevronRight, ChevronsLeft, ChevronsRight, DatabaseZap, FileStack, History, LayoutDashboard, Lock, Menu, Moon,
  PlayCircle, RefreshCw, ShieldCheck, Sun, Zap,
} from 'lucide-react'
import logo from '../assets/logo-cdm-75-branca.png'
import padrao from '../assets/padrao-sidebar.png'
import { useAdmin } from '../auth.jsx'
import { aplicarTema, hora, lerPreferencia, salvarPreferencia, temaAtual, useApi } from '../lib.js'
import { ROTULOS } from '../textos.js'

const ShellCtx = createContext({ abrirGaveta: () => {} })

// Item ativo segue a rota (v1.2, item 6): /execucoes/:id e "Em Andamento"; /historico e /historico/:id, "Historico".
const NAV = [
  { grupo: ROTULOS.grupoOperacao },
  { para: '/', rotulo: ROTULOS.painel, icone: LayoutDashboard, ativo: (p) => p === '/' },
  { para: '/nova', rotulo: ROTULOS.novaExecucao, icone: Zap, ativo: (p) => p.startsWith('/nova') },
  { para: '/andamento', rotulo: ROTULOS.emAndamento, icone: PlayCircle, badge: true, ativo: (p) => p.startsWith('/andamento') || p.startsWith('/execucoes/') },
  { para: '/historico', rotulo: ROTULOS.historico, icone: History, ativo: (p) => p.startsWith('/historico') },
  { grupo: ROTULOS.grupoConfiguracao },
  { para: '/modelos', rotulo: ROTULOS.modelosRelatorio, icone: FileStack, ativo: (p) => p.startsWith('/modelos') },
  { para: '/qualidade', rotulo: ROTULOS.qualidadeDados, icone: DatabaseZap, ativo: (p) => p.startsWith('/qualidade'), soAdmin: true },
  { rotulo: ROTULOS.agendamentos, icone: CalendarClock, embreve: 'Agendamentos entram na próxima etapa', admin: true },
  { rotulo: ROTULOS.permissoes, icone: ShieldCheck, embreve: 'Permissões entram com a autenticação (2ª etapa)', admin: true },
]

function StatusIntegracoes() {
  const { dados, carregando, recarregar } = useApi('/status', { intervalo: 60_000 })
  const verificado = dados?.verificadoEm ? `Última verificação às ${hora(dados.verificadoEm)}` : 'Verificando…'
  const item = (ok, rotOk, rotErro, erro) => (
    <span className="st" title={`${ok === false && erro ? `${erro}\n` : ''}${verificado}`}>
      <i style={{ background: ok == null ? 'var(--ink-on-shell-muted)' : ok ? 'var(--status-success)' : 'var(--status-danger)' }} aria-hidden="true" />
      <span className="txt">{ok == null ? `${ROTULOS.verificando}…` : ok ? rotOk : rotErro}</span>
    </span>
  )
  // Uma linha compacta (v1.2, item 6): o texto completo fica no title de cada indicador.
  return (
    <div className="cdm-sidebar__foot cdm-sidebar__foot--linha" aria-live="polite">
      {item(dados ? dados.questor.ok : null, 'Questor', 'Questor', dados?.questor.erro)}
      {item(dados ? dados.crm.ok : null, 'CRM', 'CRM', dados?.crm.erro)}
      <span className="sr-only-foco">{dados ? `${dados.questor.ok ? ROTULOS.questorConectado : ROTULOS.questorIndisponivel} · ${dados.crm.ok ? ROTULOS.crmConectado : ROTULOS.crmIndisponivel}` : ''}</span>
      <span className="cdm-sidebar__verif" title={verificado}>
        <span className="txt">{dados?.verificadoEm ? hora(dados.verificadoEm) : ''}</span>
        <button type="button" className={`cdm-sidebar__check${carregando ? ' is-loading' : ''}`} onClick={recarregar} disabled={carregando}
          title={`${ROTULOS.verificarAgora} · ${verificado}`} aria-label={ROTULOS.verificarAgora}>
          <RefreshCw aria-hidden="true" />
        </button>
      </span>
    </div>
  )
}

export default function AppShell({ children }) {
  const [recolhida, setRecolhida] = useState(() => lerPreferencia('central-sidebar-recolhida', false))
  const [gaveta, setGaveta] = useState(false)
  const local = useLocation()
  const { admin } = useAdmin()
  const { dados: execs } = useApi('/execucoes', { intervalo: 10_000 })
  const ativas = (execs || []).filter((e) => ['em_execucao', 'na_fila', 'pausado'].includes(e.status)).length

  useEffect(() => { setGaveta(false) }, [local.pathname])
  useEffect(() => { salvarPreferencia('central-sidebar-recolhida', recolhida) }, [recolhida])
  useEffect(() => {
    if (!gaveta) return undefined
    const esc = (e) => e.key === 'Escape' && setGaveta(false)
    document.addEventListener('keydown', esc)
    return () => document.removeEventListener('keydown', esc)
  }, [gaveta])

  return (
    <ShellCtx.Provider value={{ abrirGaveta: () => setGaveta(true) }}>
      <div className={`cdm-shell${recolhida ? ' is-collapsed' : ''}${gaveta ? ' is-drawer-open' : ''}`}>
        <a href="#conteudo" className="sr-only-foco cdm-btn cdm-btn--primary" style={{ position: 'absolute', zIndex: 60, left: 8, top: 8 }}>
          {ROTULOS.pularConteudo}
        </a>
        <aside className="cdm-sidebar" id="menu-principal" aria-label="Menu principal">
          <div className="cdm-sidebar__pattern" style={{ backgroundImage: `url(${padrao})` }} />
          <div className="cdm-sidebar__brand">
            <img src={logo} alt="CDM Contabilidade 75 anos" />
            <div className="cdm-sidebar__app">
              {ROTULOS.app}<small>{ROTULOS.departamento}</small>
            </div>
          </div>
          <nav className="cdm-nav">
            {NAV.map((n, i) => {
              if (n.grupo) return <div key={i} className="cdm-nav__group">{n.grupo}</div>
              if (n.soAdmin && !admin) return null
              const Icone = n.icone
              if (n.embreve) {
                const dica = n.admin && !admin ? ROTULOS.somenteAdministradores : n.embreve
                return (
                  <span key={i} className="cdm-nav__item is-soon" title={recolhida ? `${n.rotulo} · ${dica}` : dica} aria-disabled="true">
                    <Icone aria-hidden="true" />
                    <span className="cdm-nav__label">{n.rotulo}</span>
                    {n.admin && !admin && <Lock className="cdm-nav__lock" aria-label={ROTULOS.somenteAdministradores} />}
                  </span>
                )
              }
              return (
                <NavLink key={i} to={n.para} className="cdm-nav__item" title={n.rotulo}
                  aria-current={n.ativo(local.pathname) ? 'page' : undefined}
                  aria-label={recolhida ? n.rotulo : undefined}>
                  <Icone aria-hidden="true" />
                  <span className="cdm-nav__label">{n.rotulo}</span>
                  {n.badge && ativas > 0 && <span className="cdm-nav__badge" aria-label={`${ativas} em andamento`}>{ativas}</span>}
                </NavLink>
              )
            })}
          </nav>
          <StatusIntegracoes />
          <button type="button" className="cdm-sidebar__toggle cdm-sidebar__toggle--desktop" onClick={() => setRecolhida(!recolhida)}
            aria-expanded={!recolhida} aria-controls="menu-principal" aria-label={recolhida ? ROTULOS.expandirMenu : ROTULOS.recolherMenu}>
            {recolhida ? <ChevronsRight aria-hidden="true" /> : <ChevronsLeft aria-hidden="true" />}
            <span className="txt">{ROTULOS.recolherMenu}</span>
          </button>
        </aside>
        {gaveta && <div className="cdm-drawer-scrim" onClick={() => setGaveta(false)} aria-hidden="true" />}
        {/* key: a cada troca de página o conteúdo entra com fade + subida de 4 px */}
        <div className="cdm-body cdm-enter" key={local.pathname} id="conteudo">{children}</div>
      </div>
    </ShellCtx.Provider>
  )
}

function BotaoTema() {
  const [tema, setTema] = useState(temaAtual)
  const proximo = tema === 'dark' ? 'light' : 'dark'
  return (
    <button type="button" className="cdm-btn cdm-btn--ghost cdm-btn--icon"
      aria-label={proximo === 'dark' ? 'Usar tema escuro' : 'Usar tema claro'} title={proximo === 'dark' ? 'Tema escuro' : 'Tema claro'}
      onClick={() => { aplicarTema(proximo); setTema(proximo) }}>
      {tema === 'dark' ? <Sun aria-hidden="true" /> : <Moon aria-hidden="true" />}
    </button>
  )
}

/** Barra superior: menu (gaveta), trilha e usuário. */
export function Topbar({ trilha }) {
  const { abrirGaveta } = useContext(ShellCtx)
  const { admin, sair } = useAdmin()
  const atual = trilha[trilha.length - 1]
  return (
    <header className="cdm-topbar">
      <div className="flex items-center gap-2 min-w-0">
        <button type="button" className="cdm-btn cdm-btn--ghost cdm-btn--icon cdm-menu-btn" aria-label={ROTULOS.abrirMenu}
          aria-controls="menu-principal" onClick={abrirGaveta}>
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
        {admin && (
          <button type="button" className="cdm-pill cdm-pill--info cdm-pill--btn" onClick={sair} title={`${ROTULOS.bloquear}: sair do modo administrador`}>
            <ShieldCheck aria-hidden="true" />{ROTULOS.administrador}
          </button>
        )}
        <BotaoTema />
        <span className="cdm-avatar" aria-hidden="true">OP</span>
        <span className="nome">{ROTULOS.operadorLocal}</span>
      </div>
    </header>
  )
}
