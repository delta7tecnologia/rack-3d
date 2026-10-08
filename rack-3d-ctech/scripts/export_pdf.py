#!/usr/bin/env python3
"""Exporta o projeto do rack em PDF (A4 paisagem) com as vistas estáticas.

Uso:
    python export_pdf.py config.json -o rack.pdf [--keep-images DIR]

Renderiza a mesma página 3D num Chromium headless (Playwright, WebGL por software),
tira 4 capturas (frente, fundo, 3/4, lateral) em tema claro e monta o PDF com a logo
da CTech, os dados do projeto e a tabela de equipamentos por U.
"""
import argparse
import json
import sys
import tempfile
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_rack as br  # noqa: E402

from reportlab.lib import colors  # noqa: E402
from reportlab.lib.pagesizes import A4, landscape  # noqa: E402
from reportlab.lib.utils import ImageReader  # noqa: E402
from reportlab.pdfgen import canvas as rl_canvas  # noqa: E402
from reportlab.platypus import Table, TableStyle  # noqa: E402

ORANGE = colors.HexColor("#FF4E00")
INK = colors.HexColor("#15171A")
MUTED = colors.HexColor("#59606A")
LINE = colors.HexColor("#D6D9DD")
VIEWS = [("front", "Vista frontal"), ("rear", "Vista traseira"),
         ("iso", "Vista 3/4"), ("side", "Vista lateral")]


def shoot(html_path, outdir):
    from playwright.sync_api import sync_playwright
    shots = {}
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader",
                                    "--no-sandbox", "--ignore-gpu-blocklist"])
        ctx = b.new_context(viewport={"width": 880, "height": 1100}, device_scale_factor=2,
                            color_scheme="light", reduced_motion="reduce")
        pg = ctx.new_page()
        errors = []
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.goto(Path(html_path).resolve().as_uri())
        pg.add_style_tag(content=".hint{display:none!important}")
        pg.wait_for_function("window.__rackReady===true", timeout=30000)
        for key, _ in VIEWS:
            pg.click(f'[data-view="{key}"]')
            pg.wait_for_timeout(500)
            path = Path(outdir) / f"{key}.png"
            pg.locator("#stage").screenshot(path=str(path))
            shots[key] = path
        b.close()
    if errors:
        print("AVISO: erros na página:", "; ".join(errors), file=sys.stderr)
    return shots


def unit_rows(cfg):
    """Linhas (faixa, nome, altura, sub) em ordem de cima para baixo, com faixas livres."""
    nu = int(cfg["rack"]["u"])
    units = sorted(cfg.get("unidades", []), key=lambda c: c["u"])
    rows, n, i = [], 1, 0
    while n <= nu:
        if i < len(units) and units[i]["u"] == n:
            c = units[i]
            h = c.get("h") or br.default_h(c)
            rows.append((rng(n, h), c.get("nome") or c["tipo"], f"{h}U", False))
            for it in c.get("itens", []):
                rows.append(("", it.get("nome") or it["tipo"], "", True))
            n += h
            i += 1
        else:
            s = n
            while n <= nu and not (i < len(units) and units[i]["u"] == n):
                n += 1
            rows.append((rng(s, n - s), "Livre", f"{n - s}U", False))
    return rows


def rng(u, h):
    return f"U{u}" if h == 1 else f"U{u}-{u + h - 1}"


def table(rows, header, width):
    data = [header] + [[r[0], ("    " if r[3] else "") + r[1], r[2]] for r in rows]
    t = Table(data, colWidths=[44, width - 44 - 30, 30])
    st = [("FONT", (0, 0), (-1, 0), "Helvetica-Bold", 8),
          ("TEXTCOLOR", (0, 0), (-1, 0), MUTED),
          ("FONT", (0, 1), (-1, -1), "Helvetica", 9),
          ("TEXTCOLOR", (0, 1), (-1, -1), INK),
          ("LINEBELOW", (0, 0), (-1, 0), 0.8, ORANGE),
          ("LINEBELOW", (0, 1), (-1, -1), 0.3, LINE),
          ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
          ("ALIGN", (2, 0), (2, -1), "RIGHT")]
    for i, r in enumerate(rows, start=1):
        if r[1] == "Livre":
            st.append(("TEXTCOLOR", (0, i), (-1, i), MUTED))
        if r[3]:
            st.append(("TEXTCOLOR", (1, i), (1, i), MUTED))
            st.append(("FONT", (1, i), (1, i), "Helvetica", 8.5))
    t.setStyle(TableStyle(st))
    return t


def make_pdf(cfg, shots, out):
    r = cfg["rack"]
    nu = int(r["u"])
    nome = r.get("nome") or f"Rack {nu}U"
    cliente = cfg.get("cliente", "")
    marca = " ".join(x for x in (r.get("marca", ""), r.get("modelo", "")) if x).strip()
    used, free = br.occupancy(cfg)
    PW, PH = landscape(A4)
    M = 36
    c = rl_canvas.Canvas(str(out), pagesize=(PW, PH))
    c.setTitle(f"{cliente} {nome}".strip())
    c.setAuthor("CTech Solutions Tecnologia")

    def footer(pg):
        c.setStrokeColor(ORANGE); c.setLineWidth(1.2); c.line(M, 30, PW - M, 30)
        c.setFont("Helvetica", 8); c.setFillColor(MUTED)
        c.drawString(M, 18, f"CTech Solutions Tecnologia  ·  {cliente}  ·  {nome}".replace("  ·  ", " · ") if cliente else f"CTech Solutions Tecnologia · {nome}")
        c.drawRightString(PW - M, 18, f"{date.today().strftime('%d/%m/%Y')} · página {pg}")

    # --- página 1: resumo
    logo = ImageReader(str(br.ASSETS / "logo-ctech-claro.png"))
    lw = 190
    lh = lw * 136 / 700
    c.drawImage(logo, M, PH - M - lh, width=lw, height=lh, mask="auto")
    y = PH - M - lh - 30
    c.setFillColor(ORANGE); c.setFont("Helvetica-Bold", 9)
    c.drawString(M, y, ("PROJETO DE MONTAGEM" + (f" · {cliente.upper()}" if cliente else "")))
    y -= 32
    c.setFillColor(INK); c.setFont("Helvetica-Bold", 30)
    c.drawString(M, y, nome.upper())
    y -= 22
    facts = []
    if cliente: facts.append(("Cliente", cliente))
    if r.get("local"): facts.append(("Local", r["local"]))
    if marca: facts.append(("Marca", marca))
    facts += [("Dimensões externas (L x A x P)",
               f"{br.fmt_mm(r['largura'])} x {br.fmt_mm(r['altura'])} x {br.fmt_mm(r['profundidade'])} mm"),
              ("Altura útil", f"{nu}U ({nu * br.U_MM:.0f} mm), padrão 19 pol."),
              ("Ocupação", f"{used}U em uso, {free}U livres")]
    colw = (PW - 2 * M) / 3
    for i, (k, v) in enumerate(facts):
        cx = M + (i % 3) * colw
        cy = y - (i // 3) * 40
        c.setFont("Helvetica", 7.5); c.setFillColor(MUTED); c.drawString(cx, cy, k.upper())
        c.setFont("Helvetica-Bold", 11); c.setFillColor(INK); c.drawString(cx, cy - 14, v)
    y -= 40 * ((len(facts) + 2) // 3) + 10

    rows = unit_rows(cfg)
    half = (PW - 2 * M - 30) / 2
    tf = table(rows, ["U", "FRENTE, DE CIMA PARA BAIXO", "ALT."], half)
    w, h = tf.wrap(half, 0)
    tf.drawOn(c, M, y - h)
    rear = [(rng(x["u"], x.get("h", 1)), x.get("nome") or "Régua de tomadas AC", f"{x.get('h', 1)}U", False)
            for x in sorted(cfg.get("traseira", []), key=lambda z: z["u"])]
    if rear:
        tr = table(rear, ["U", "PARTE DE TRÁS", "ALT."], half)
        w2, h2 = tr.wrap(half, 0)
        tr.drawOn(c, M + half + 30, y - h2)
    footer(1)
    c.showPage()

    # --- páginas de vistas
    pages = [VIEWS[0:2], VIEWS[2:4]]
    boxw = (PW - 2 * M - 20) / 2
    for pi, pair in enumerate(pages, start=2):
        c.setFillColor(ORANGE); c.setFont("Helvetica-Bold", 9)
        c.drawString(M, PH - M - 4, f"{nome.upper()}" + (f" · {cliente.upper()}" if cliente else ""))
        for k, (key, label) in enumerate(pair):
            img = ImageReader(str(shots[key]))
            iw, ih = img.getSize()
            s = min(boxw / iw, (PH - 2 * M - 50) / ih)
            dw, dh = iw * s, ih * s
            x0 = M + k * (boxw + 20) + (boxw - dw) / 2
            y0 = PH - M - 24 - dh
            c.drawImage(img, x0, y0, width=dw, height=dh)
            c.setStrokeColor(LINE); c.setLineWidth(0.6); c.rect(x0, y0, dw, dh)
            c.setFillColor(INK); c.setFont("Helvetica-Bold", 10)
            c.drawString(x0, y0 - 14, label)
        footer(pi)
        c.showPage()
    c.save()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("-o", "--out", default="rack.pdf")
    ap.add_argument("--keep-images", metavar="DIR")
    a = ap.parse_args()
    cfg = json.loads(Path(a.config).read_text())
    errs, warns = br.validate(cfg)
    for w in warns:
        print("AVISO:", w, file=sys.stderr)
    if errs:
        for e in errs:
            print("ERRO:", e, file=sys.stderr)
        sys.exit(1)
    with tempfile.TemporaryDirectory() as td:
        html_path = Path(td) / "rack.html"
        page, _ = br.build(cfg, offline=True)
        html_path.write_text(page)
        imgdir = Path(a.keep_images) if a.keep_images else Path(td)
        imgdir.mkdir(parents=True, exist_ok=True)
        shots = shoot(html_path, imgdir)
        make_pdf(cfg, shots, a.out)
    print(f"ok: {a.out}")


if __name__ == "__main__":
    main()
