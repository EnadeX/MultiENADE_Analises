"""
Figura da arquitetura do MultiENADE (fluxo implementado), pedida na revisão do orientador (O19, 2026-12-02).

Mesma identidade e escala de gerar_figuras.py: 620 px de largura, inserida com 450 pt, texto ≥ 13 px
(≈ 9,4 pt na página). Os nomes de arquivos e tabelas vêm do repositório EnadeX_Backend (multi_enade/).

Uso: python3 gerar_figura_arquitetura.py   (HTML + PNG 3x, precisa do chromium headless do Playwright)
"""
import glob
import os
import subprocess
from pathlib import Path

AQUI = Path(__file__).resolve().parent
NOME = "figura_arquitetura_multienade"
INK, INK_MUTED, BORDER, SURFACE, ACCENT = "#0c3350", "#4a6270", "#d3e5e8", "#ffffff", "#087380"
FONTE = "Roboto, 'Segoe UI', 'Helvetica Neue', Arial, system-ui, sans-serif"
LARG = 620
T_ROT, T_SUB = 15, 13


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def txt(x, y, s, size, cor, peso=400):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{cor}" text-anchor="middle" '
            f'font-weight="{peso}">{esc(s)}</text>')


def caixa(x, y, w, h, linhas, modulo=False):
    """Caixa com título e linhas de apoio, centradas."""
    fundo = BORDER if modulo else SURFACE
    borda = "none" if modulo else ACCENT
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fundo}" stroke="{borda}" stroke-width="1.5"/>']
    passo = 19
    y0 = y + h / 2 - (len(linhas) - 1) * passo / 2 + 5
    for i, l in enumerate(linhas):
        out.append(txt(x + w / 2, y0 + i * passo, l, T_ROT if i == 0 else T_SUB,
                       INK if i == 0 else INK_MUTED, 500 if i == 0 else 400))
    return "".join(out)


def seta(x1, y1, x2, y2):
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2 - 2:.1f}" stroke="{INK_MUTED}" '
            f'stroke-width="1.5" marker-end="url(#ponta)"/>')


svg = ['<defs><marker id="ponta" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
       f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{INK_MUTED}"/></marker></defs>']
XC, W, H, GAP = 90, 440, 56, 26
y = 12
etapas_topo = [
    ["Microdados do ENADE 2021 (INEP)", "arquivos de texto, um por grupo de variáveis"],
    ["Preparação (util_etl.py, refino_arq*.py)", "recorte: grupos 4004 e 4006, Norte e Nordeste"],
    ["Banco PostgreSQL (Supabase)", "uma tabela por arquivo (tbl_arqN_2021)"],
]
for i, linhas in enumerate(etapas_topo):
    svg.append(caixa(XC, y, W, H, linhas))
    if i < len(etapas_topo) - 1:
        svg.append(seta(310, y + H, 310, y + H + GAP))
    y += H + GAP
y_base_banco = y - GAP
# três módulos lado a lado
y_mod, h_mod, w_mod, folga = y + 8, 78, 192, 12
modulos = [
    ["Agrupamento", "K-Means (k = 3)", "modelo_clusters.py"],
    ["Regressão", "Random Forest e SHAP", "modelo_regressao.py"],
    ["Associação", "Apriori", "modelo_associacao.py"],
]
centros = []
for j, linhas in enumerate(modulos):
    x = 10 + j * (w_mod + folga)
    centros.append(x + w_mod / 2)
    svg.append(caixa(x, y_mod, w_mod, h_mod, linhas, modulo=True))
    svg.append(seta(310, y_base_banco, x + w_mod / 2, y_mod))
y = y_mod + h_mod + GAP + 8
for cx in centros:
    svg.append(seta(cx, y_mod + h_mod, 310 + (cx - 310) * 0.25, y))
etapas_base = [
    ["Resultados gravados", "modelos (.joblib) e tabelas tbl_multi_enade_*"],
    ["API FastAPI (/api/multienade)", "GET relatorio-*  ·  POST reprocessar/*"],
    ["Painel do EnadeX (Next.js)", "abas de regressão, agrupamento e regras"],
]
for i, linhas in enumerate(etapas_base):
    svg.append(caixa(XC, y, W, H, linhas))
    if i < len(etapas_base) - 1:
        svg.append(seta(310, y + H, 310, y + H + GAP))
    y += H + GAP
altura = int(y - GAP + 12)

titulo = "Fluxo de dados do MultiENADE, dos microdados do INEP ao painel do EnadeX"
html = f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(titulo)}</title>
<style>
  html,body {{ margin:0; background:{SURFACE}; color:{INK}; font-family:{FONTE}; }}
  .fig {{ width:{LARG}px; }}
  svg text {{ font-family:{FONTE}; }}
</style></head>
<body><div class="fig">
<svg xmlns="http://www.w3.org/2000/svg" width="{LARG}" height="{altura}" viewBox="0 0 {LARG} {altura}" role="img" aria-label="{esc(titulo)}">
<rect width="{LARG}" height="{altura}" fill="{SURFACE}"/>
{''.join(svg)}
</svg></div>
</body></html>"""
(AQUI / f"{NOME}.html").write_text(html, encoding="utf-8")

chrome = sorted(glob.glob(os.path.expanduser(
    "~/.cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell")))
assert chrome, "chromium headless do Playwright não encontrado"
subprocess.run([chrome[-1], "--headless", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=3",
                f"--window-size={LARG},{altura}", f"--screenshot={AQUI / (NOME + '.png')}",
                (AQUI / f"{NOME}.html").as_uri()], check=True, capture_output=True)
print(f"ok: {NOME} ({LARG}x{altura})")
