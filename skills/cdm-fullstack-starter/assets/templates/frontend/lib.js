import { useCallback, useEffect, useRef, useState } from 'react'
import { api } from './api.js'

// ---------- Tema claro/escuro ----------
const CHAVE_TEMA = 'central-tema'

export function temaAtual() {
  return document.documentElement.dataset.theme === 'dark' ? 'dark' : 'light'
}

export function aplicarTema(tema) {
  document.documentElement.dataset.theme = tema
  document.documentElement.classList.toggle('dark', tema === 'dark')
  try {
    localStorage.setItem(CHAVE_TEMA, tema)
  } catch {
    /* navegação privada: o tema vale só para esta aba */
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

// ---------- Formatação ----------
const MESES = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro', 'novembro', 'dezembro']
const MESES_CURTOS = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez']

export const num = (n) => (n ?? 0).toLocaleString('pt-BR')

export function competenciaExtenso(comp) {
  if (!comp) return ''
  const [a, m] = comp.split('-').map(Number)
  return `${MESES[m - 1]} ${a}`
}

export function competenciaCurta(comp) {
  if (!comp) return ''
  const [a, m] = comp.split('-').map(Number)
  return `${MESES_CURTOS[m - 1]}/${a}`
}

export function dataHora(iso, { comAno = false } = {}) {
  if (!iso) return '—'
  const d = new Date(iso)
  const hoje = new Date()
  const hh = d.toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' })
  if (d.toDateString() === hoje.toDateString()) return `Hoje ${hh}`
  const dd = d.toLocaleDateString('pt-BR', comAno ? undefined : { day: '2-digit', month: '2-digit' })
  return `${dd} ${hh}`
}

export function hora(iso, segundos = false) {
  if (!iso) return ''
  return new Date(iso).toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit', ...(segundos ? { second: '2-digit' } : {}) })
}

export function duracao(segundos) {
  if (segundos == null) return null
  if (segundos < 60) return `${Math.max(1, Math.round(segundos))} s`
  const min = Math.round(segundos / 60)
  if (min < 60) return `${min} min`
  return `${Math.floor(min / 60)} h ${String(min % 60).padStart(2, '0')} min`
}

export function duracaoEntre(inicio, fim) {
  if (!inicio || !fim) return null
  return duracao((new Date(fim) - new Date(inicio)) / 1000)
}

export const plural = (n, um, varios) => `${num(n)} ${n === 1 ? um : varios}`

export const PERIODICIDADE = { mensal: 'Mensal', quinzenal: 'Quinzenal', sob_demanda: 'Sob demanda' }

export const versaoCurta = (v) => (v ? `v${v.replace(/\.0$/, '')}` : '')

// ---------- Dados assíncronos ----------
/** Carrega `caminho` da API; `intervalo` (ms) refaz a leitura enquanto a tela estiver aberta. */
export function useApi(caminho, { intervalo = null, ativo = true } = {}) {
  const [estado, setEstado] = useState({ dados: null, erro: null, carregando: true, caminho })
  // Token da leitura vigente: uma resposta atrasada de um caminho anterior (ou de antes de desmontar) é descartada.
  const token = useRef(0)

  const carregar = useCallback(async () => {
    if (!caminho) return
    const meu = token.current
    try {
      const dados = await api.get(caminho)
      if (meu === token.current) setEstado({ dados, erro: null, carregando: false, caminho })
    } catch (erro) {
      if (meu === token.current) setEstado((s) => ({ ...s, erro, carregando: false }))
    }
  }, [caminho])

  useEffect(() => {
    token.current += 1
    if (!ativo) return undefined
    // Caminho novo: não mostra os dados do anterior enquanto carrega.
    setEstado((s) => (s.caminho === caminho ? { ...s, carregando: true } : { dados: null, erro: null, carregando: true, caminho }))
    carregar()
    let id
    if (intervalo) id = setInterval(carregar, intervalo)
    return () => {
      token.current += 1
      if (id) clearInterval(id)
    }
  }, [carregar, intervalo, ativo, caminho])

  const { dados, erro, carregando } = estado.caminho === caminho ? estado : { dados: null, erro: null, carregando: true }
  return { dados, erro, carregando, recarregar: carregar }
}

/** Competência (aaaa-mm) no fuso local, `meses` para trás. Dia fixo 1: sem estouro em 29-31 nem virada UTC. */
export function competenciaLocal(meses = 0) {
  const hoje = new Date()
  const d = new Date(hoje.getFullYear(), hoje.getMonth() - meses, 1)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}`
}
