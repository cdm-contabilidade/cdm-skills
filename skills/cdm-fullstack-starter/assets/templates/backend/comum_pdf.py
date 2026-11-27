"""Pecas comuns dos relatorios PDF no padrao CDM (A4 paisagem, faixa navy, secoes com barra, grade, paginacao).

Extraido de relatorios_questor_cdm/scripts/pdf_empresa.py e pdf_experiencia.py, mantendo medidas, fontes e cores
dos relatorios validados em 24/11/2026.
"""

import calendar
import datetime as dt

from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas

from config import LOGO_PDF

NAVY, RED, GRAY, LINE = HexColor("#0B2A4A"), HexColor("#C62828"), HexColor("#666666"), HexColor("#CCCCCC")
SOFT, INK = HexColor("#EEF2F7"), HexColor("#111111")
W, H = landscape(A4)
L, R = 15 * mm, W - 15 * mm
BOTTOM = 24 * mm  # minimo; cada relatorio usa Pagina.bottom, calculado pela altura do rodape
MIUDAS = {"de", "da", "do", "das", "dos", "e"}


def add_months(d: dt.date, n: int) -> dt.date:
    m = d.month - 1 + n
    y, m = d.year + m // 12, m % 12 + 1
    return dt.date(y, m, min(d.day, calendar.monthrange(y, m)[1]))


def fdata(d: dt.date) -> str:
    return d.strftime("%d/%m/%Y")


def cap(nome: str) -> str:
    p = nome.lower().split()
    return " ".join(w if (i and w in MIUDAS) else w.capitalize() for i, w in enumerate(p))


def nome_cabe(nome: str, maxw: float, fonte: str = "Helvetica-Bold", tam: float = 10) -> str:
    """Nome capitalizado; se nao couber, abrevia os nomes do meio (mantem o 1o e o ultimo)."""
    p = cap(nome).split()
    if stringWidth(" ".join(p), fonte, tam) <= maxw:
        return " ".join(p)
    for i in range(1, len(p) - 1):
        if p[i].lower() in MIUDAS or len(p[i]) <= 2:
            continue
        p[i] = p[i][0].upper() + "."
        if stringWidth(" ".join(p), fonte, tam) <= maxw:
            break
    return " ".join(p)


def colunas_x(cols: list[tuple[str, float, str]]) -> list[float]:
    xs = [L]
    for _, largura, _a in cols:
        xs.append(xs[-1] + largura * mm)
    xs[-1] = R
    return xs


# Rodape (v1.2, item 1): fora do fluxo, numa faixa reservada. "Emitido em"/"Pagina X de Y" a 5 mm, a linha de
# referencia (CNPJ, competencia, codigo CRM) logo acima e as legendas do modelo empilhadas por cima.
FONTE_RODAPE = 7.5
Y_EMITIDO, Y_REF, ENTRE_LEGENDAS = 5 * mm, 9 * mm, 3.6 * mm
FOLGA_RODAPE = 6 * mm  # distancia minima entre a ultima linha da tabela e o rodape


def quebrar_legendas(legendas: list[str]) -> list[str]:
    return [ln for t in legendas for ln in simpleSplit(t, "Helvetica", FONTE_RODAPE, R - L)]


def margem_inferior(legendas: list[str], com_ref: bool) -> float:
    """bottomMargin = altura do rodape + 6 mm: nenhuma linha do relatorio desce abaixo disso."""
    base = (Y_REF if com_ref else Y_EMITIDO) + 4 * mm
    n = len(quebrar_legendas(legendas))
    topo = (base + (n - 1) * ENTRE_LEGENDAS if n else (Y_REF if com_ref else Y_EMITIDO)) + 2.8 * mm
    return max(BOTTOM, topo + FOLGA_RODAPE)


class Pagina:
    """Canvas com os elementos fixos do padrao CDM. `desenhar(pg)` e chamado duas vezes: a 1a conta as paginas.

    `legendas`: textos do rodape do modelo (iguais em toda pagina). `ref`: linha com CNPJ, competencia e codigo CRM.
    `meta`: Subject/Keywords do PDF (o TI usa para conferencia e automacao, v1.2 item 4).
    """

    def __init__(self, destino, titulo_doc: str, cols, titulo: str, linhas_topo: list[str], empresa: str, cnpj: str,
                 emissao: str, total_paginas: int, legendas: list[str], resumo: str | None = None,
                 ref: str | None = None, meta: dict | None = None):
        self.c = canvas.Canvas(destino, pagesize=(W, H))
        self.c.setTitle(titulo_doc)
        if meta:
            self.c.setSubject(meta.get("subject", ""))
            self.c.setKeywords(meta.get("keywords", ""))
        self.c.setAuthor("CDM Contabilidade - Central de Extração e Emissão")
        self.cols, self.xs = cols, colunas_x(cols)
        self.titulo, self.linhas_topo = titulo, linhas_topo
        self.empresa, self.cnpj, self.emissao = empresa, cnpj, emissao
        self.total, self.pagina = total_paginas, 1
        self.legendas = quebrar_legendas(legendas)
        self.ref = ref
        self.bottom = margem_inferior(legendas, bool(ref))
        self.resumo = resumo  # linha opcional abaixo do CNPJ (ex.: contagens do relatorio)

    def put(self, i: int, y: float, txt: str, align: str | None = None) -> None:
        """Texto na coluna i: "l" esquerda, "r" direita, "c" centro."""
        a = align or self.cols[i][2]
        if a == "l":
            self.c.drawString(self.xs[i] + 2.5 * mm, y, txt)
        elif a == "c":
            self.c.drawCentredString((self.xs[i] + self.xs[i + 1]) / 2, y, txt)
        else:
            self.c.drawRightString(self.xs[i + 1] - 2.5 * mm, y, txt)

    def centro(self, i: int) -> float:
        return (self.xs[i] + self.xs[i + 1]) / 2

    def topo(self) -> float:
        c = self.c
        c.setFillColor(NAVY)
        c.rect(0, H - 26 * mm, W, 26 * mm, fill=1, stroke=0)
        lh = 17 * mm
        lw = lh * 2560 / 1137
        if LOGO_PDF.exists():
            c.drawImage(str(LOGO_PDF), L, H - 26 * mm + 4.5 * mm, width=lw, height=lh, mask="auto")
        c.setFillColor(white)
        c.setFont("Helvetica-Bold", 14)
        c.drawRightString(R, H - 11 * mm, self.titulo)
        c.setFont("Helvetica", 9)
        for i, linha in enumerate(self.linhas_topo[:2]):
            c.drawRightString(R, H - (16.5 + 4.5 * i) * mm, linha)
        y = H - 36 * mm
        c.setFillColor(NAVY)
        tam = 12.0
        while stringWidth(self.empresa, "Helvetica-Bold", tam) > R - L and tam > 8:
            tam -= 0.5
        c.setFont("Helvetica-Bold", tam)
        c.drawString(L, y, self.empresa)
        y -= 5 * mm
        c.setFillColor(GRAY)
        c.setFont("Helvetica", 9.5)
        c.drawString(L, y, f"CNPJ: {self.cnpj}")
        if self.resumo:
            y -= 4.5 * mm
            c.setFillColor(INK)
            c.setFont("Helvetica", 9)
            c.drawString(L, y, self.resumo)
        return y - 9 * mm

    def rodape(self) -> None:
        c = self.c
        c.setFillColor(GRAY)
        c.setFont("Helvetica", FONTE_RODAPE)
        y = (Y_REF if self.ref else Y_EMITIDO) + 4 * mm
        for ln in reversed(self.legendas):  # a primeira legenda fica por cima
            c.drawString(L, y, ln)
            y += ENTRE_LEGENDAS
        if self.ref:
            c.drawString(L, Y_REF, self.ref)
        c.drawString(L, Y_EMITIDO, f"Emitido em {self.emissao}")
        c.drawRightString(R, Y_EMITIDO, f"Página {self.pagina} de {self.total}")

    def grade(self, y_top: float, y_bot: float, vaos: list[tuple[float, float, int, int]] | None = None) -> None:
        """Linhas verticais da tabela. `vaos`: (y_alto, y_baixo, col_ini, col_fim) de celulas mescladas (as divisorias
        internas entre col_ini e col_fim nao atravessam esse trecho)."""
        c = self.c
        c.setStrokeColor(LINE)
        c.setLineWidth(0.5)
        for i, x in enumerate(self.xs):
            cortes = sorted((alto, baixo) for alto, baixo, ci, cf in (vaos or []) if ci < i <= cf
                            and baixo < y_top and alto > y_bot)
            y = y_top
            for alto, baixo in sorted(cortes, reverse=True):
                if alto < y:
                    c.line(x, y, x, alto)
                y = min(y, baixo)
            if y > y_bot:
                c.line(x, y, x, y_bot)
        c.line(L, y_bot, R, y_bot)

    def cab(self, y: float) -> None:
        c = self.c
        c.setFillColor(SOFT)
        c.rect(L, y - 2.5 * mm, R - L, 8 * mm, fill=1, stroke=0)
        c.setFillColor(NAVY)
        for i, (t, largura, _a) in enumerate(self.cols):
            tam = 8.5  # cabecalho longo encolhe ate caber na coluna
            while stringWidth(t, "Helvetica-Bold", tam) > (largura - 4) * mm and tam > 6.5:
                tam -= 0.25
            c.setFont("Helvetica-Bold", tam)
            self.put(i, y, t)

    def secao(self, y: float, t: str, cor, n: int, desc: str, cont: bool = False) -> None:
        c = self.c
        c.setFillColor(cor)
        c.rect(L, y - 1.5 * mm, 1.6 * mm, 7 * mm, fill=1, stroke=0)
        c.setFont("Helvetica-Bold", 11)
        tt = t + (" (continuação)" if cont else "")
        c.drawString(L + 4 * mm, y, tt)
        tw = c.stringWidth(tt, "Helvetica-Bold", 11)
        c.setFillColor(GRAY)
        c.setFont("Helvetica", 8.5)
        c.drawString(L + 6 * mm + tw, y, f"{desc}  ({n} {'colaborador' if n == 1 else 'colaboradores'})")

    def paragrafos(self, y: float, textos: list[str], tam: float = 9.5, entre: float = 2.5 * mm) -> float:
        c = self.c
        c.setFillColor(INK)
        c.setFont("Helvetica", tam)
        for t in textos:
            for ln in simpleSplit(t, "Helvetica", tam, R - L):
                c.drawString(L, y, ln)
                y -= tam * 0.45 * mm * 1.25
            y -= entre
        return y

    def altura_paragrafos(self, textos: list[str], tam: float = 9.5, entre: float = 2.5 * mm) -> float:
        linhas = sum(len(simpleSplit(t, "Helvetica", tam, R - L)) for t in textos)
        return linhas * tam * 0.45 * mm * 1.25 + entre * len(textos)

    def nova_pagina(self) -> float:
        self.rodape()
        self.c.showPage()
        self.pagina += 1
        return self.topo()

    def linha_separadora(self, y: float) -> None:
        self.c.setStrokeColor(LINE)
        self.c.setLineWidth(0.4)
        self.c.line(L, y + 1.5 * mm, R, y + 1.5 * mm)

    def vazio(self, y: float) -> float:
        self.c.setFillColor(GRAY)
        self.c.setFont("Helvetica-Oblique", 9)
        self.c.drawString(L + 2.5 * mm, y, "Nenhum colaborador nesta situação.")
        return y - 8 * mm

    def fechar(self) -> int:
        self.rodape()
        self.c.save()
        return self.pagina


class IntegridadePDF(RuntimeError):
    """O PDF montado nao tem as linhas do resumo: o arquivo nao pode ir para a pasta de saida (v1.2, item 1)."""


def conferir_integridade(desenhadas: int, esperadas: int, unidade: str) -> None:
    if desenhadas != esperadas:
        raise IntegridadePDF(f"Inconsistência na montagem do PDF ({desenhadas} de {esperadas} {unidade})")


def linha_ref(cnpj: str, meta: dict | None) -> str | None:
    if not meta:
        return None
    aaaa, mes = meta["competencia"].split("-")
    return f"CNPJ {cnpj} · Competência {mes}/{aaaa} · Ref. CRM {meta['codigo_crm']}"


def metadados(empresa: dict, meta: dict | None) -> dict | None:
    if not meta:
        return None
    from services.documento import so_caracteres

    cnpj = so_caracteres(empresa["cnpj"])
    return {"subject": f"{meta['codigo_crm']} - {meta['descricao_crm']}",
            "keywords": f"cnpj={cnpj};competencia={meta['competencia']};codigo_crm={meta['codigo_crm']};"
                        f"codigo_questor={empresa['codigo']};execucao={meta.get('execucao', '')};versao={meta.get('versao', 1)}"}


def gerar_duas_passadas(desenhar, destino) -> int:
    """Desenha uma vez em memoria para saber o total de paginas e depois grava no destino com 'Pagina X de Y'."""
    import io

    total = desenhar(io.BytesIO(), 1)
    return desenhar(str(destino), total)


# Selos de situacao (afastamentos, v1.2 item 2): tom -> (texto, fundo)
TONS_SELO = {"ambar": (HexColor("#8A5A00"), HexColor("#FDF3DF")), "azul": (HexColor("#1A4E85"), HexColor("#E8F0F9")),
             "cinza": (HexColor("#4A5361"), HexColor("#EEF1F5"))}
FONTE_SELO, ALTURA_LINHA_SELO = 6.5, 4.2 * mm


def linhas_selo(texto: str, largura: float) -> list[str]:
    return simpleSplit(texto, "Helvetica-Bold", FONTE_SELO, largura - 3 * mm)


def desenhar_selo(c, x: float, y: float, texto: str, tom: str, largura: float) -> float:
    """Selo em uma ou mais linhas a partir da linha de base y; devolve a base da ultima linha."""
    cor, fundo = TONS_SELO[tom]
    for ln in linhas_selo(texto, largura):
        w = stringWidth(ln, "Helvetica-Bold", FONTE_SELO) + 3 * mm
        c.setFillColor(fundo)
        c.roundRect(x, y - 1.2 * mm, w, 3.8 * mm, 0.8 * mm, fill=1, stroke=0)
        c.setFillColor(cor)
        c.setFont("Helvetica-Bold", FONTE_SELO)
        c.drawString(x + 1.5 * mm, y, ln)
        y -= ALTURA_LINHA_SELO
    return y + ALTURA_LINHA_SELO


__all__ = [
    "NAVY", "RED", "GRAY", "INK", "L", "R", "BOTTOM", "mm", "stringWidth",
    "add_months", "fdata", "cap", "nome_cabe", "Pagina", "gerar_duas_passadas", "IntegridadePDF",
    "conferir_integridade", "linha_ref", "metadados", "linhas_selo", "desenhar_selo", "ALTURA_LINHA_SELO",
]
