import { useEffect, useRef, useState } from 'react'
import {
  AlertTriangle, Check, CheckCircle2, CircleAlert, Info, Inbox, Loader2, MinusCircle, PauseCircle, XCircle,
} from 'lucide-react'
import { useAdmin } from '../auth.jsx'
import { hora, num } from '../lib.js'
import { ROTULOS } from '../textos.js'

/** Os 7 pontos do manual. `carregando`: acendem em sequência (um dourado por vez), ciclo de 1,4 s. */
export function Dots({ ativo = 2, carregando = false, rotulo }) {
  return (
    <span className={`cdm-dots${carregando ? ' cdm-dots--loading' : ''}`} role={carregando ? 'status' : undefined}
      aria-hidden={carregando ? undefined : 'true'} aria-label={carregando ? (rotulo || 'Carregando') : undefined}>
      {Array.from({ length: 7 }, (_, i) => <i key={i} className={!carregando && i === ativo ? 'is-on' : undefined} />)}
    </span>
  )
}

export function PageTitle({ eyebrow, forte, leve, dots = 2 }) {
  return (
    <div className="cdm-pagetitle">
      <span className="cdm-pagetitle__eyebrow">{eyebrow}</span>
      <h1>
        {forte} <span>{leve}</span>
      </h1>
      <Dots ativo={dots} />
    </div>
  )
}

const ICONE_BANNER = { info: Info, warning: AlertTriangle, danger: CircleAlert, success: CheckCircle2 }

export function Banner({ tipo = 'info', children, papel, className = '' }) {
  const Icone = ICONE_BANNER[tipo]
  return (
    <div className={`cdm-banner cdm-banner--${tipo} ${className}`} role={papel}>
      <Icone aria-hidden="true" />
      <div className="min-w-0">{children}</div>
    </div>
  )
}

export function Vazio({ titulo, children, icone: Icone = Inbox, acao }) {
  return (
    <div className="cdm-empty">
      <span className="cdm-empty__mark"><Icone aria-hidden="true" /></span>
      <h3>{titulo}</h3>
      {children && <p>{children}</p>}
      {acao}
    </div>
  )
}

/** Carregamento: esqueleto com brilho (sem spinner de página inteira) e o carregador de 7 pontos da marca. */
export function Carregando({ texto = 'Carregando…', linhas = 3 }) {
  return (
    <div className="flex flex-col gap-3 py-4" role="status" aria-live="polite">
      <div className="flex items-center gap-3 text-muted small"><Dots carregando rotulo={texto} />{texto}</div>
      {Array.from({ length: linhas }, (_, i) => <span key={i} className="cdm-skeleton" style={{ width: `${92 - i * 14}%` }} />)}
    </div>
  )
}

/** Erro para o operador em frase simples; o detalhe técnico (quando houver) só para o administrador. */
export function Erro({ erro, tentarDeNovo }) {
  const { admin } = useAdmin()
  if (!erro) return null
  return (
    <Banner tipo="danger" papel="alert">
      <div className="flex items-center gap-3 flex-wrap">
        <span><strong>Não foi possível carregar.</strong> {erro.message}</span>
        {tentarDeNovo && (
          <button type="button" className="cdm-btn cdm-btn--secondary cdm-btn--sm" onClick={tentarDeNovo}>{ROTULOS.tentarDeNovo}</button>
        )}
      </div>
      {admin && erro.tecnico && (
        <details className="mt-2">
          <summary className="cursor-pointer small">{ROTULOS.detalhesTecnicos}</summary>
          <code className="code block mt-1" style={{ overflowWrap: 'anywhere' }}>{erro.tecnico}</code>
        </details>
      )}
    </Banner>
  )
}

// Status de execução e de cliente -> pílula. Só "Em Execução" gira (v1.1, item 6).
const PILULA_EXEC = {
  na_fila: ['neutral', ROTULOS.stNaFila, MinusCircle],
  em_execucao: ['info', ROTULOS.stEmExecucao, Loader2, true],
  pausado: ['warning', ROTULOS.stPausado, PauseCircle],
  cancelado: ['neutral', ROTULOS.stCancelado, XCircle],
  concluido: ['success', ROTULOS.stConcluido, CheckCircle2],
  concluido_com_falhas: ['warning', ROTULOS.stConcluidoFalhas, AlertTriangle],
}

export function PilulaExecucao({ status }) {
  const [tipo, texto, Icone, girando] = PILULA_EXEC[status] || ['neutral', status, Info]
  return (
    <span key={status} className={`cdm-pill cdm-pill--${tipo}${girando ? ' cdm-pill--running' : ''}`}>
      <Icone aria-hidden="true" />
      {texto}
    </span>
  )
}

export function rotuloItem(item) {
  switch (item.status) {
    case 'fila': return ['neutral', ROTULOS.stNaFila]
    case 'extraindo': return ['info', ROTULOS.stExtraindo, true]
    case 'gerando': return ['info', ROTULOS.stGerandoPdf, true]
    case 'salvando': return ['info', ROTULOS.stSalvando, true]
    // v1.2, item 5: o status e so o resultado tecnico; datas em vermelho etc. vao para Pontos de Atencao.
    case 'concluido':
      if (item.postagem === 'postado') return ['success', ROTULOS.stPostadoCrm]
      if (item.postagem === 'falha_postagem') return ['danger', ROTULOS.stFalhaPostagem]
      if (item.postagem === 'liberado') return ['success', ROTULOS.stLiberado]
      return ['success', ROTULOS.stGerado]
    case 'ignorado': return ['neutral', ROTULOS.stIgnorado]
    case 'falha': return ['danger', ROTULOS.stFalha]
    case 'cancelado': return ['neutral', ROTULOS.stCancelado]
    default: return ['neutral', item.status]
  }
}

export function PilulaItem({ item }) {
  const [tipo, texto, emAndamento] = rotuloItem(item)
  const Icone = emAndamento ? Loader2 : tipo === 'success' ? Check : tipo === 'danger' ? XCircle : tipo === 'warning' ? AlertTriangle : MinusCircle
  return (
    <span key={item.status} className={`cdm-pill cdm-pill--${tipo}${emAndamento ? ' cdm-pill--running' : ''}`}>
      <Icone aria-hidden="true" />
      {texto}
    </span>
  )
}

/** Barra empilhada do lote (v1.2, item 5): verde = gerado/liberado/postado, vermelho = falha, azul = processando,
 *  cinza = ignorado; o resto e a fila. Pontos de atencao do conteudo nao mudam a cor. */
export function ProgressoLote({ contagens, total, altura }) {
  const pct = (n) => `${total ? (n / total) * 100 : 0}%`
  const feitos = total - contagens.fila - contagens.processando
  const valor = total ? Math.round((feitos / total) * 100) : 0
  return (
    <div className="cdm-progress" style={altura ? { height: altura } : undefined} role="progressbar"
      aria-valuenow={valor} aria-valuemin={0} aria-valuemax={100} aria-label="Progresso do lote">
      <span className="is-success" style={{ width: pct(contagens.concluido) }} />
      <span className="is-danger" style={{ width: pct(contagens.falha) }} />
      <span className="is-neutral" style={{ width: pct(contagens.ignorado + contagens.cancelado) }} />
      <span className="is-running" style={{ width: pct(contagens.processando) }} />
    </div>
  )
}

export function LegendaLote({ contagens }) {
  return (
    <div className="cdm-legend">
      <span><i style={{ background: 'var(--status-success)' }} />{ROTULOS.gerados} <b>{contagens.concluido}</b></span>
      <span><i style={{ background: 'var(--status-danger)' }} />{ROTULOS.falhas} <b>{contagens.falha}</b></span>
      <span><i style={{ background: 'var(--border-strong)' }} />{ROTULOS.ignorados} <b>{contagens.ignorado + contagens.cancelado}</b></span>
      <span><i style={{ background: 'var(--action-primary)' }} />{ROTULOS.processando} <b>{contagens.processando}</b></span>
      <span><i style={{ background: 'var(--surface-sunken)', outline: '1px solid var(--border-strong)' }} />{ROTULOS.naFila} <b>{contagens.fila}</b></span>
      {(contagens.liberado > 0 || contagens.postado > 0) && <span>{ROTULOS.liberados} <b>{contagens.liberado + contagens.postado + (contagens.falha_postagem || 0)}</b></span>}
      {contagens.postado > 0 && <span>{ROTULOS.postados} <b>{contagens.postado}</b></span>}
    </div>
  )
}

const ICONE_LOG = { ok: CheckCircle2, err: XCircle, run: Loader2, warn: AlertTriangle, info: Info }

export function Log({ eventos, semHora = false }) {
  return (
    <ul className={`cdm-log${semHora ? ' cdm-log--sem-hora' : ''}`}>
      {eventos.map((e, i) => {
        const Icone = ICONE_LOG[e.tipo] || Info
        return (
          <li key={e.id ?? i}>
            {!semHora && <time dateTime={e.quando}>{hora(e.quando, true)}</time>}
            <Icone className={e.tipo} aria-label={{ ok: 'sucesso', err: 'erro', run: 'em andamento', warn: 'alerta', info: 'informação' }[e.tipo]} />
            <div className="min-w-0">
              {e.codigo ? `${e.codigo} · ${e.nome ?? ''}` : e.titulo ?? e.texto}
              {(e.codigo || e.detalhe) && <small>{e.codigo ? e.texto : e.detalhe}</small>}
            </div>
          </li>
        )
      })}
    </ul>
  )
}

export function Toggle({ ligado, aoMudar, rotulo, desabilitado, id }) {
  return (
    <button type="button" id={id} role="switch" className="cdm-toggle" aria-checked={ligado} aria-label={rotulo}
      disabled={desabilitado} onClick={() => aoMudar(!ligado)} />
  )
}

const reduzirMovimento = () => typeof window !== 'undefined' && window.matchMedia?.('(prefers-reduced-motion: reduce)').matches

/** Número de KPI: conta de 0 até o valor na primeira carga (600 ms, uma vez só). */
export function ValorKpi({ valor, prefixo = '' }) {
  const [mostrado, setMostrado] = useState(() => (reduzirMovimento() ? valor : 0))
  const animou = useRef(false)
  useEffect(() => {
    if (animou.current || reduzirMovimento() || !valor) { setMostrado(valor); return undefined }
    animou.current = true
    const inicio = performance.now()
    let raf
    const passo = (t) => {
      const p = Math.min(1, (t - inicio) / 600)
      setMostrado(Math.round(valor * (1 - (1 - p) ** 3)))
      if (p < 1) raf = requestAnimationFrame(passo)
    }
    raf = requestAnimationFrame(passo)
    return () => cancelAnimationFrame(raf)
  }, [valor])
  return <>{prefixo}{num(mostrado)}</>
}

/** Modal acessível: foco inicial, Esc fecha, foco volta ao gatilho. Overlay com fade e caixa de 0,98 → 1. */
export function Modal({ titulo, descricao, children, rodape, aoFechar, largo = false }) {
  const ref = useRef(null)
  // A página que abre o modal pode re-renderizar (polling) com um aoFechar novo: o efeito roda só ao abrir,
  // para não puxar o foco de volta nem perder o elemento que abriu o modal.
  const fechar = useRef(aoFechar)
  fechar.current = aoFechar
  useEffect(() => {
    const anterior = document.activeElement
    ref.current?.querySelector('input, select, textarea, button, [href]')?.focus()
    const tecla = (e) => {
      if (e.key === 'Escape') fechar.current()
      if (e.key === 'Tab' && ref.current) {
        const foco = [...ref.current.querySelectorAll('button:not([disabled]), [href], input, select, textarea')]
        if (!foco.length) return
        const [primeiro, ultimo] = [foco[0], foco[foco.length - 1]]
        if (e.shiftKey && document.activeElement === primeiro) { e.preventDefault(); ultimo.focus() }
        else if (!e.shiftKey && document.activeElement === ultimo) { e.preventDefault(); primeiro.focus() }
      }
    }
    document.addEventListener('keydown', tecla)
    return () => {
      document.removeEventListener('keydown', tecla)
      anterior?.focus?.()
    }
  }, [])
  return (
    <div className="cdm-overlay" onMouseDown={(e) => e.target === e.currentTarget && fechar.current()}>
      <div className={`cdm-modal${largo ? ' cdm-modal--largo' : ''}`} role="dialog" aria-modal="true" aria-labelledby="modal-titulo" ref={ref}>
        <div className="cdm-modal__head">
          <h2 id="modal-titulo">{titulo}</h2>
          {descricao && <p>{descricao}</p>}
        </div>
        <div className="cdm-modal__body">{children}</div>
        <div className="cdm-modal__foot">{rodape}</div>
      </div>
    </div>
  )
}

/** Pontos de Atencao (v1.2, item 5): chips informativos do conteudo do relatorio. */
export function ChipsAtencao({ chips }) {
  if (!chips?.length) return <span className="text-muted">—</span>
  return (
    <span className="cdm-chips-atencao">
      {chips.map((c) => (
        <span key={c.tipo} className={`cdm-chip-atencao cdm-chip-atencao--${c.tipo}`}>{c.texto}</span>
      ))}
    </span>
  )
}
