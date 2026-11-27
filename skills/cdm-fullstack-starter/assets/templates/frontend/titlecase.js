// Referencia: rotulo() e toTitleCasePtBR() da Central de Extracao (frontend/src/textos.js).
// Em um projeto novo, coloque estas funcoes em src/textos.js junto do objeto ROTULOS.

/** Rótulo com variáveis: rotulo('iniciarRelatorios', { n: '436' }). */
export function rotulo(chave, vars = {}) {
  const base = ROTULOS[chave] ?? chave
  return base.replace(/\{(\w+)\}/g, (_, k) => (vars[k] ?? `{${k}}`))
}

// ---------- Verificação (usada só nos testes) ----------
export const MINUSCULAS = new Set(['a', 'o', 'as', 'os', 'à', 'ao', 'aos', 'de', 'da', 'do', 'das', 'dos', 'e', 'em', 'na', 'no',
  'nas', 'nos', 'para', 'por', 'pela', 'pelo', 'com', 'sem', 'até', 'ou', 'como'])  // 'como': tabela De → Para da spec
export const SIGLAS = new Set(['CRM', 'PDF', 'CSV', 'ZIP', 'API', 'CNPJ', 'DP', 'TI'])

/** Title Case pt-BR: maiúscula nas palavras principais; artigos/preposições curtas em minúscula (exceto a 1ª);
 *  siglas, números e marcadores ({n}, ·, +) intactos; em palavras com hífen só a primeira parte muda;
 *  a palavra logo após "(" começa maiúscula. */
export function toTitleCasePtBR(texto) {
  let primeira = true
  return texto.split(' ').map((bruta) => {
    const m = bruta.match(/^([^\p{L}\d{]*)(.*?)([^\p{L}\d}]*)$/u)
    const [, antes, palavra, depois] = m
    if (!palavra || /^[\d{]/.test(palavra) || SIGLAS.has(palavra)) {
      if (palavra) primeira = false
      return bruta
    }
    const [cabeca, ...resto] = palavra.split('-')
    const minuscula = cabeca.toLowerCase()
    const inicioDeParentese = antes.includes('(')  // '(Sem Dobra)': abre um trecho novo
    const nova = !primeira && !inicioDeParentese && MINUSCULAS.has(minuscula) ? minuscula : minuscula.charAt(0).toUpperCase() + minuscula.slice(1)
    primeira = false
    return antes + [nova, ...resto].join('-') + depois
  }).join(' ')
}
