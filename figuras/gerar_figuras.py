"""
Gera as figuras do artigo (HTML + SVG com a identidade do front-end) e as exporta como PNG.

Só leitura: lê os CSVs e resumos de ../saida e grava aqui, em figuras/.
Cores e fontes de EnadeX_Frontend/lib/brand/tokens.ts (tema claro, superfície branca do artigo).

Tamanho: cada figura é desenhada com 620 px de largura e inserida no artigo com 450 pt (largura útil
da página A4 com margens de 72 pt). Assim, 1 px do desenho vira ~0,73 pt na página: o menor texto
(13 px) fica com ~9,4 pt e os rótulos principais (15 px) com ~11 pt. Um gráfico por imagem.

Uso: python3 gerar_figuras.py            (HTML + PNG 3x, precisa do chromium headless do Playwright)
     python3 gerar_figuras.py --sem-png  (só HTML)
"""
import csv
import glob
import os
import statistics as st
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
SAIDA = AQUI.parent / "saida"

# ------------------------------------------------------------------ tokens (tokens.ts, tema claro)
INK, INK_MUTED, BORDER, SURFACE = "#0c3350", "#4a6270", "#d3e5e8", "#ffffff"
ACCENT = "#087380"
S1, S2, S3 = "#0c3350", "#206f6f", "#2e96dc"   # series-1..3, nesta ordem
FONTE = "Roboto, 'Segoe UI', 'Helvetica Neue', Arial, system-ui, sans-serif"   # --font-data
LARG = 620
T_TICK, T_NOTA, T_ROT, T_VAL = 13, 13.5, 15, 14.5   # tamanhos em px (≈ 9,4 / 9,8 / 10,9 / 10,5 pt na página)


def num(v, casas=2, sinal=False):
    s = f"{v:+.{casas}f}" if sinal else f"{v:.{casas}f}"
    return s.replace("-", "−").replace(".", ",")


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def txt(x, y, s, size=T_ROT, cor=INK, anchor="start", peso=400, extra=""):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{cor}" text-anchor="{anchor}" '
            f'font-weight="{peso}" {extra}>{esc(s)}</text>')


HALO = f'stroke="{SURFACE}" stroke-width="5" paint-order="stroke"'


def hline(x1, x2, y, cor=BORDER):
    return f'<line x1="{x1:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y:.1f}" stroke="{cor}" stroke-width="1"/>'


def vline(x, y1, y2, cor=BORDER, w=1):
    return f'<line x1="{x:.1f}" y1="{y1:.1f}" x2="{x:.1f}" y2="{y2:.1f}" stroke="{cor}" stroke-width="{w}"/>'


def barra_h(x0, x1, y, h, cor):
    """Barra horizontal com ponta de dados arredondada (4px) e base reta."""
    if abs(x1 - x0) < 0.5:
        return ""
    r = min(4, abs(x1 - x0) / 2, h / 2)
    s = 1 if x1 >= x0 else -1
    return (f'<path d="M{x0:.1f},{y:.1f} H{x1 - s * r:.1f} Q{x1:.1f},{y:.1f} {x1:.1f},{y + r:.1f} '
            f'V{y + h - r:.1f} Q{x1:.1f},{y + h:.1f} {x1 - s * r:.1f},{y + h:.1f} H{x0:.1f} Z" fill="{cor}"/>')


def barra_v(x, y0, y1, w, cor):
    """Coluna com topo arredondado (4px) e base reta (y0 = base, y1 = topo)."""
    if abs(y0 - y1) < 0.5:
        return ""
    r = min(4, w / 2, abs(y0 - y1) / 2)
    return (f'<path d="M{x:.1f},{y0:.1f} V{y1 + r:.1f} Q{x:.1f},{y1:.1f} {x + r:.1f},{y1:.1f} '
            f'H{x + w - r:.1f} Q{x + w:.1f},{y1:.1f} {x + w:.1f},{y1 + r:.1f} V{y0:.1f} Z" fill="{cor}"/>')


def chave(x, y, nome, cor):
    return f'<rect x="{x}" y="{y - 11}" width="13" height="13" rx="3" fill="{cor}"/>' + txt(x + 20, y, nome, T_ROT)


def rot_y(x, y, s):
    return (f'<text x="{x}" y="{y:.0f}" font-size="{T_NOTA}" fill="{INK_MUTED}" text-anchor="middle" '
            f'transform="rotate(-90 {x} {y:.0f})">{esc(s)}</text>')


def rotulo2(x, y, l1, l2, destaque=False):
    """Rótulo de linha em duas linhas, alinhado à direita."""
    return (txt(x, y - 3, l1, T_ROT, INK, "end", 500 if destaque else 400)
            + txt(x, y + 15, l2, T_TICK, INK_MUTED, "end"))


def pagina(nome, titulo, svg, altura, tabela_html):
    html = f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(titulo)}</title>
<style>
  :root {{ --ink:{INK}; --ink-muted:{INK_MUTED}; --border:{BORDER}; --surface:{SURFACE}; }}
  html,body {{ margin:0; background:var(--surface); color:var(--ink); font-family:{FONTE}; }}
  .fig {{ width:{LARG}px; }}
  svg text {{ font-family:{FONTE}; font-variant-numeric: tabular-nums; }}
  details {{ margin:16px; font-size:13px; color:var(--ink-muted); }}
  table {{ border-collapse:collapse; margin-top:8px; }}
  td,th {{ border:1px solid var(--border); padding:4px 8px; text-align:left; }}
</style></head>
<body><div class="fig">
<svg xmlns="http://www.w3.org/2000/svg" width="{LARG}" height="{altura}" viewBox="0 0 {LARG} {altura}" role="img" aria-label="{esc(titulo)}">
<rect width="{LARG}" height="{altura}" fill="{SURFACE}"/>
{svg}
</svg></div>
<details><summary>Dados da figura</summary>{tabela_html}</details>
</body></html>"""
    (AQUI / f"{nome}.html").write_text(html, encoding="utf-8")
    return nome, altura


def tabela(cab, linhas):
    h = "".join(f"<th>{esc(c)}</th>" for c in cab)
    b = "".join("<tr>" + "".join(f"<td>{esc(str(c))}</td>" for c in l) + "</tr>" for l in linhas)
    return f"<table><tr>{h}</tr>{b}</table>"


def ler(nome):
    with open(SAIDA / nome, encoding="utf-8") as f:
        return list(csv.DictReader(f))


figuras = []

# ================================================================== Figuras 1 e 2: escolha de k (um painel cada)
ks = ler("a2_escolha_k.csv")
kk = [int(r["k"]) for r in ks]
estab = [float(r["estabilidade (ARI médio)"]) for r in ks]
sil = [float(r["silhouette média"]) for r in ks]


def painel_k(nome, titulo, rot_eixo, vals, vmin, vmax, ticks, limite=None, rot_lim=""):
    out = []
    yt, yb, xl, xr = 24, 330, 76, LARG - 24
    ey = lambda v: yb - (v - vmin) / (vmax - vmin) * (yb - yt)
    ex = lambda k: xl + (k - 2) / 6 * (xr - xl)
    for t in ticks:
        out.append(hline(xl, xr, ey(t)))
        out.append(txt(xl - 10, ey(t) + 4.5, num(t, 2), T_TICK, INK_MUTED, "end"))
    if limite is not None:
        out.append(hline(xl, xr, ey(limite), INK_MUTED))
        out.append(txt(xr, ey(limite) - 8, rot_lim, T_NOTA, INK_MUTED, "end"))
    pts = " ".join(f"{ex(k):.1f},{ey(v):.1f}" for k, v in zip(kk, vals))
    out.append(f'<polyline points="{pts}" fill="none" stroke="{S1}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>')
    for k, v in zip(kk, vals):
        d = k == 3
        out.append(f'<circle cx="{ex(k):.1f}" cy="{ey(v):.1f}" r="{7 if d else 5}" fill="{ACCENT if d else S1}" stroke="{SURFACE}" stroke-width="2"/>')
        if d:
            out.append(txt(ex(k) + 12, ey(v) - 10, f"k = 3: {num(v, 3)}", T_VAL, INK, peso=500, extra=HALO))
        out.append(txt(ex(k), yb + 22, str(k), T_TICK, INK_MUTED, "middle"))
    out.append(txt((xl + xr) / 2, yb + 46, "número de grupos (k)", T_NOTA, INK_MUTED, "middle"))
    out.append(rot_y(18, (yt + yb) / 2, rot_eixo))
    return pagina(nome, titulo, "".join(out), yb + 60,
                  tabela(["k", rot_eixo], [[k, num(v, 3)] for k, v in zip(kk, vals)]))


figuras.append(painel_k("figura_1_estabilidade_k", "Estabilidade do agrupamento para k de 2 a 8",
                        "estabilidade (ARI médio entre 20 sementes)", estab, 0.5, 1.0,
                        [0.5, 0.6, 0.7, 0.8, 0.9, 1.0], 0.80, "mínimo exigido: 0,80"))
figuras.append(painel_k("figura_2_silhouette_k", "Silhouette do agrupamento para k de 2 a 8",
                        "silhouette média", sil, 0.10, 0.22, [0.10, 0.13, 0.16, 0.19, 0.22]))

# ================================================================== Figura 3: ARI conforme as perguntas usadas
dados = [("Todas as perguntas", "as 23 variáveis", 0.855),
         ("Sem financiamento", "aulas práticas e ação afirmativa", 0.142),
         ("Só aulas práticas", "QE_I63", 0.059), ("Só ação afirmativa", "QE_I15", 0.110),
         ("Só financiamento", "QE_I11", 0.868)]   # a6_robustez_convergencia.md (i)
svg = []
xl, xr = 250, LARG - 60
ex = lambda v: xl + v * (xr - xl)
topo, linha = 50, 62
yb = topo + linha * len(dados)
for t in [0, 0.2, 0.4, 0.6, 0.8, 1.0]:
    svg.append(vline(ex(t), topo, yb))
    svg.append(txt(ex(t), yb + 22, num(t, 1), T_TICK, INK_MUTED, "middle"))
svg.append(vline(ex(0.2), topo - 26, yb, INK_MUTED))
svg.append(vline(ex(0.5), topo - 26, yb, INK_MUTED))
svg.append(txt(ex(0.2) - 6, topo - 12, "abaixo: some", T_NOTA, INK_MUTED, "end"))
svg.append(txt(ex(0.5) + 6, topo - 12, "acima: continua", T_NOTA, INK_MUTED, "start"))
for i, (l1, l2, v) in enumerate(dados):
    y = topo + i * linha + linha / 2
    svg.append(rotulo2(xl - 14, y, l1, l2))
    svg.append(barra_h(ex(0), ex(v), y - 11, 22, S1))
    svg.append(txt(ex(v) + 8, y + 5, num(v, 3), T_VAL, INK, extra=HALO))
svg.append(vline(ex(0), topo, yb, INK_MUTED))
svg.append(txt((xl + xr) / 2, yb + 46, "ARI entre os grupos e a divisão pública × privada", T_NOTA, INK_MUTED, "middle"))
figuras.append(pagina("figura_3_ari_perguntas", "Concordância dos grupos com a divisão pública × privada conforme as perguntas usadas",
                      "".join(svg), yb + 60, tabela(["perguntas", "ARI"], [[f"{a} ({b})", num(v, 3)] for a, b, v in dados])))

# ================================================================== Figura 4: escada de modelos
ORDEM = [("0", "0 · média", "nenhuma variável"), ("1", "1 · só pública", "regressão linear"),
         ("2", "2 · pública + econômicos", "regressão linear"), ("3", "3 · modelo final", "14 variáveis, Random Forest"),
         ("3L", "3L · 14 variáveis", "regressão linear"), ("4", "4 · final + categoria", "Random Forest"),
         ("5", "5 · sem as substitutas", "Random Forest")]
rows = [r for r in ler("a8_escada_dobras.csv") if r["alvo"] == "NT_GER_c"]
por = {k: [float(r["r2"]) for r in rows if r["degrau"] == k] for k, _, _ in ORDEM}
svg = []
xl, xr = 210, LARG - 56
vmin, vmax = -0.6, 0.8
ex = lambda v: xl + (v - vmin) / (vmax - vmin) * (xr - xl)
topo, linha = 40, 56
yb = topo + linha * len(ORDEM)
svg.append(txt(xl, 20, "pontos claros: as 50 avaliações · ponto escuro: média", T_NOTA, INK_MUTED))
for t in [-0.6, -0.4, -0.2, 0, 0.2, 0.4, 0.6, 0.8]:
    svg.append(vline(ex(t), topo, yb))
    svg.append(txt(ex(t), yb + 22, num(t, 1), T_TICK, INK_MUTED, "middle"))
svg.append(vline(ex(0), topo, yb, INK_MUTED))
for i, (k, l1, l2) in enumerate(ORDEM):
    y = topo + i * linha + linha / 2
    d = k == "3"
    svg.append(rotulo2(xl - 14, y, l1, l2, d))
    vals = sorted(por[k])
    for j, v in enumerate(vals):
        jit = ((j * 7) % 11 - 5) * 1.6
        svg.append(f'<circle cx="{ex(max(v, vmin)):.1f}" cy="{y + jit:.1f}" r="3.5" fill="{S3}" fill-opacity="0.35"/>')
    m = st.mean(vals)
    svg.append(f'<circle cx="{ex(m):.1f}" cy="{y:.1f}" r="7" fill="{ACCENT if d else S1}" stroke="{SURFACE}" stroke-width="2"/>')
    svg.append(txt(min(ex(max(vals)) + 10, LARG - 50), y + 5, num(m, 2), T_VAL, INK, "start", 500 if d else 400, HALO))
svg.append(txt(ex(0) + 6, yb + 46, "0 = prever a média", T_NOTA, INK_MUTED))
svg.append(txt(xr, yb + 68, "R² (alvo: nota centrada por área)", T_NOTA, INK_MUTED, "end"))
figuras.append(pagina("figura_4_escada_modelos", "Escada de modelos: R² nas 50 avaliações da validação cruzada repetida",
                      "".join(svg), yb + 82,
                      tabela(["modelo", "R² médio", "desvio", "mínimo", "máximo"],
                             [[f"{l1} ({l2})", num(st.mean(por[k]), 3), num(st.pstdev(por[k]), 3), num(min(por[k]), 3), num(max(por[k]), 3)]
                              for k, l1, l2 in ORDEM])))

# ================================================================== Figura 5: R² em 100 divisões 80/20
div_rows = [r for r in ler("a8_divisoes_80_20.csv") if r["alvo"] == "NT_GER" and r["PCA"] == "global"]
div = [float(r["r2"]) for r in div_rows]
pub = [float(r["r2"]) for r in div_rows if r["semente"] == "42"][0]
assert len(div) == 100
lo, hi, lb = 0.05, 0.70, 0.05
nb = round((hi - lo) / lb)
cont = [0] * nb
for v in div:
    cont[min(nb - 1, max(0, int((v - lo) // lb)))] += 1
media = st.mean(div)
acima = sum(v < pub for v in div)
svg = []
yt, yb, xl, xr = 96, 400, 64, LARG - 20
cmax = 30
ey = lambda c: yb - c / cmax * (yb - yt)
ex = lambda v: xl + (v - lo) / (hi - lo) * (xr - xl)
for t in range(0, 31, 5):
    svg.append(hline(xl, xr, ey(t), BORDER if t else INK_MUTED))
    svg.append(txt(xl - 10, ey(t) + 4.5, str(t), T_TICK, INK_MUTED, "end"))
wb = (xr - xl) / nb
for i, c in enumerate(cont):
    svg.append(barra_v(xl + i * wb + 1, yb, ey(c), wb - 2, S3))
for i in range(0, nb + 1, 2):
    svg.append(txt(ex(lo + i * lb), yb + 22, num(lo + i * lb, 2), T_TICK, INK_MUTED, "middle"))
xm, xp = ex(media), ex(pub)
svg.append(vline(xm, 30, yb, INK_MUTED, 2))
svg.append(vline(xp, 62, yb, ACCENT, 2))
svg.append(txt(xm - 8, 44, "média das 100", T_VAL, INK, "end"))
svg.append(txt(xm - 8, 62, f"divisões: {num(media, 2)}", T_VAL, INK, "end"))
svg.append(txt(xp + 8, 76, f"teste publicado: {num(pub, 3)}", T_VAL, INK, "start", 500))
svg.append(txt(xp + 8, 94, f"acima de {acima} das 100", T_VAL, INK, "start"))
svg.append(rot_y(16, (yt + yb) / 2, "número de divisões"))
svg.append(txt((xl + xr) / 2, yb + 46, "R² no teste (nota bruta, 33 cursos por divisão)", T_NOTA, INK_MUTED, "middle"))
figuras.append(pagina("figura_5_r2_100_divisoes", "Distribuição do R² do modelo final em 100 divisões treino/teste diferentes",
                      "".join(svg), yb + 60,
                      tabela(["faixa de R²", "divisões"], [[f"{num(lo + i * lb)} a {num(lo + (i + 1) * lb)}", c] for i, c in enumerate(cont)])))

# ================================================================== Figura 6: SHAP por variável e bloco
SUBST = {"QE_I13_A", "QE_I13_B", "QE_I13_D", "CO_TURNO_GRADUACAO_4", "QE_I11_A", "QE_I12_A"}
ECON = {"PCA_ECON_1", "PCA_ECON_2"}
ROT = {"QE_I13_B": "bolsa de iniciação científica", "QE_I13_A": "nenhuma bolsa acadêmica",
       "PCA_ECON_1": "índice de trabalho e renda", "QE_I04_media": "escolaridade do pai",
       "PCA_ECON_2": "2º componente econômico", "QE_I24_A": "idioma estrangeiro na instituição",
       "QE_I57": "domínio dos conteúdos", "QE_I13_D": "bolsa de monitoria ou tutoria",
       "QE_I19_B": "incentivo dos pais", "QE_I15_E": "cota com 2 ou mais critérios",
       "CO_TURNO_GRADUACAO_4": "turno noturno", "QE_I11_A": "curso gratuito",
       "QE_I15_C": "cota de renda", "QE_I12_A": "sem auxílio de permanência"}
BLOCOS = [("Substitutas do tipo de instituição", S1), ("Índice econômico", S2), ("Demais variáveis", S3)]
bloco = lambda v: 0 if v in SUBST else 1 if v in ECON else 2
shap = sorted(ler("a4_shap_variaveis.csv"), key=lambda r: -float(r["média |SHAP| (pts)"]))
partes = [59, 23, 18]   # a4_shap_direcao.md, SHAP por bloco fora da dobra
svg = [txt(24, 22, "Participação de cada bloco na contribuição total", T_NOTA, INK_MUTED)]
cx, wt = 24, LARG - 48
for (nome, cor), p in zip(BLOCOS, partes):
    w = wt * p / 100 - 2
    svg.append(f'<rect x="{cx:.1f}" y="34" width="{w:.1f}" height="28" rx="4" fill="{cor}"/>')
    svg.append(txt(cx + 10, 53, f"{p}%", T_VAL, "#ffffff", peso=500))
    cx += w + 2
svg.append(chave(24, 92, BLOCOS[0][0], BLOCOS[0][1]))
svg.append(chave(24, 116, BLOCOS[1][0], BLOCOS[1][1]))
svg.append(chave(220, 116, BLOCOS[2][0], BLOCOS[2][1]))
svg.append(txt(24, 152, "Efeito na nota prevista: cursos no quartil mais alto da", T_NOTA, INK_MUTED))
svg.append(txt(24, 170, "variável menos os do quartil mais baixo (pontos)", T_NOTA, INK_MUTED))
xl, xr = 236, LARG - 52
vmin, vmax = -4, 4.5
ex = lambda v: xl + (v - vmin) / (vmax - vmin) * (xr - xl)
topo, linha = 186, 42
yb = topo + linha * len(shap)
for t in range(-3, 5):
    svg.append(vline(ex(t), topo, yb))
    svg.append(txt(ex(t), yb + 22, num(t, 0, sinal=t != 0), T_TICK, INK_MUTED, "middle"))
for i, r in enumerate(shap):
    v = r["variável"]
    ef = float(r["efeito típico Q4 − Q1 (pts)"])
    y = topo + i * linha + linha / 2
    svg.append(rotulo2(xl - 12, y, ROT[v], v))
    svg.append(barra_h(ex(0), ex(ef), y - 9, 18, BLOCOS[bloco(v)][1]))
    svg.append(txt(ex(ef) + (7 if ef >= 0 else -7), y + 5, num(ef, 1, sinal=True), T_VAL, INK,
                   "start" if ef >= 0 else "end", extra=HALO))
svg.append(vline(ex(0), topo - 4, yb, INK_MUTED))
svg.append(txt(ex(-4), yb + 46, "← reduz", T_NOTA, INK_MUTED))
svg.append(txt(ex(4.5), yb + 46, "aumenta →", T_NOTA, INK_MUTED, "end"))
figuras.append(pagina("figura_6_shap", "Contribuição das variáveis para a nota prevista (SHAP), por bloco e com direção",
                      "".join(svg), yb + 60,
                      tabela(["variável", "bloco", "média |SHAP| (pts)", "efeito Q4 − Q1 (pts)"],
                             [[r["variável"], BLOCOS[bloco(r["variável"])][0], r["média |SHAP| (pts)"], r["efeito típico Q4 − Q1 (pts)"]] for r in shap])))

# ================================================================== Figura 7: R² dentro de cada setor
dados = [("1 · só pública", "regressão linear", 0.0, 0.0), ("2 · pública +", "econômicos (linear)", 0.359, 0.094),
         ("3 · modelo final", "Random Forest", 0.588, 0.262)]   # a6_robustez_convergencia.md (iii)
svg = [chave(64, 24, "Cursos públicos (74)", S1), chave(290, 24, "Cursos privados (87)", S2)]
yt, yb, xl, xr = 56, 360, 64, LARG - 16
vmax = 0.7
ey = lambda v: yb - v / vmax * (yb - yt)
for t in [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7]:
    svg.append(hline(xl, xr, ey(t), BORDER if t else INK_MUTED))
    svg.append(txt(xl - 10, ey(t) + 4.5, num(t, 1), T_TICK, INK_MUTED, "end"))
banda = (xr - xl) / 3
for i, (l1, l2, pu, pr) in enumerate(dados):
    c = xl + banda * i + banda / 2
    if pu == pr == 0:
        svg.append(txt(c, yb - 30, "0 nos dois setores", T_NOTA, INK_MUTED, "middle"))
        svg.append(txt(c, yb - 12, "(por construção)", T_NOTA, INK_MUTED, "middle"))
    for j, (v, cor) in enumerate(((pu, S1), (pr, S2))):
        if v == 0:
            continue
        x = c - 37 + j * 38
        svg.append(barra_v(x, yb, ey(v), 36, cor))
        svg.append(txt(x + 18, ey(v) - 8, num(v, 2), T_VAL, INK, "middle"))
    svg.append(txt(c, yb + 24, l1, T_ROT, INK, "middle"))
    svg.append(txt(c, yb + 42, l2, T_TICK, INK_MUTED, "middle"))
svg.append(rot_y(16, (yt + yb) / 2, "R² dentro do setor"))
figuras.append(pagina("figura_7_r2_dentro_setor", "Variação da nota explicada dentro de cada setor (previsões fora do treino)",
                      "".join(svg), yb + 56,
                      tabela(["modelo", "públicas", "privadas"], [[f"{a} {b}", num(c), num(d)] for a, b, c, d in dados])))

# ================================================================== exportar PNG
if "--sem-png" not in sys.argv:
    chrome = sorted(glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell")))
    assert chrome, "chromium headless do Playwright não encontrado"
    for nome, altura in figuras:
        subprocess.run([chrome[-1], "--headless", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=3",
                        f"--window-size={LARG},{altura}", f"--screenshot={AQUI / (nome + '.png')}",
                        (AQUI / f"{nome}.html").as_uri()], check=True, capture_output=True)
print("ok:", ", ".join(f"{n} ({LARG}x{a})" for n, a in figuras))
