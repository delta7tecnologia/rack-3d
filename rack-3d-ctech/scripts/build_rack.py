#!/usr/bin/env python3
"""Gera a página HTML 3D do rack a partir de um config.json.

Uso:
    python build_rack.py config.json -o rack.html            # versão para publicar (three.js via CDN)
    python build_rack.py config.json -o rack.html --offline  # three.js embutido (usado para o PDF)

Valida o briefing antes de gerar: sai com código 1 se houver erro (equipamentos
sobrepostos, fora do rack, altura externa menor que a altura útil) e imprime avisos
para o que é só suspeito (equipamentos largos demais na bandeja, etc.).
"""
import argparse
import base64
import html
import json
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
ASSETS = SKILL / "assets"
U_MM = 44.45

TIPOS = {"patch_panel", "cover", "organizador", "switch", "balun", "roteador",
         "nobreak", "servidor", "bandeja", "generico"}
TIPOS_TRASEIRA = {"regua", "generico"}
DEV_TIPOS = {"hex", "onu", "roteador_wifi", "dvr", "controladora_led", "dispositivo"}
DEV_W = {"hex": 113, "onu": 150, "roteador_wifi": 140, "dvr": 270,
         "controladora_led": 144, "dispositivo": 150}
DEV_H = {"hex": 28, "onu": 32, "roteador_wifi": 38, "dvr": 42,
         "controladora_led": 40, "dispositivo": 40}
COM_PORTAS = {"patch_panel", "switch", "balun", "roteador"}


def default_h(c):
    if c["tipo"] == "patch_panel":
        return -(-int(c.get("portas", 24)) // 24)
    if c["tipo"] == "nobreak":
        return 2
    return 1


def validate(cfg):
    errs, warns = [], []
    r = cfg.get("rack")
    if not r:
        return ["config sem o bloco 'rack'"], warns
    for k in ("u", "largura", "altura", "profundidade"):
        if not isinstance(r.get(k), (int, float)) or r[k] <= 0:
            errs.append(f"rack.{k} precisa ser um número maior que zero")
    if errs:
        return errs, warns
    nu = int(r["u"])
    if r["altura"] <= nu * U_MM:
        errs.append(f"altura externa {r['altura']} mm não comporta {nu}U ({nu * U_MM:.1f} mm úteis)")
    if r["largura"] < 500:
        warns.append("largura externa menor que 500 mm: o padrão de 19 pol. (482,6 mm) não cabe")
    if r["profundidade"] < 300:
        warns.append("profundidade externa muito pequena; equipamentos serão recortados")

    occ = {}
    for i, c in enumerate(cfg.get("unidades", [])):
        t = c.get("tipo")
        if t not in TIPOS:
            errs.append(f"unidades[{i}]: tipo '{t}' desconhecido (use: {', '.join(sorted(TIPOS))})")
            continue
        if not isinstance(c.get("u"), int):
            errs.append(f"unidades[{i}] ({t}): falta o campo 'u' (posição inicial)")
            continue
        h = c.get("h") or default_h(c)
        c["h"] = h
        if c["u"] < 1 or c["u"] + h - 1 > nu:
            errs.append(f"unidades[{i}] ({c.get('nome', t)}): U{c['u']}-U{c['u'] + h - 1} fora do rack de {nu}U")
            continue
        for k in range(c["u"], c["u"] + h):
            if k in occ:
                errs.append(f"U{k} usado duas vezes: '{occ[k]}' e '{c.get('nome', t)}'")
            occ[k] = c.get("nome", t)
        if t == "bandeja":
            pw = 436.6
            itens = c.get("itens", [])
            tot = 0
            for j, it in enumerate(itens):
                tt = it.get("tipo")
                if tt not in DEV_TIPOS:
                    errs.append(f"unidades[{i}].itens[{j}]: tipo '{tt}' desconhecido (use: {', '.join(sorted(DEV_TIPOS))})")
                    continue
                tot += it.get("w", DEV_W[tt]) + (12 if j else 0)
                hh = it.get("h", DEV_H[tt])
                if hh > 41.4 and (c["u"] - 1 in occ):
                    warns.append(f"'{it.get('nome', tt)}' tem {hh} mm e passa da altura da bandeja; o U acima (U{c['u'] - 1}) está ocupado")
            if tot > pw:
                errs.append(f"itens da bandeja '{c.get('nome', 'bandeja')}' somam {tot:.0f} mm; cabem {pw:.0f} mm de largura")
        if t in ("patch_panel", "switch", "balun", "roteador"):
            n = c.get("portas", 8 if t == "roteador" else 24)
            if n > 48:
                warns.append(f"'{c.get('nome', t)}': mais de 48 portas: o desenho do painel fica apertado")

    for i, c in enumerate(cfg.get("traseira", [])):
        t = c.get("tipo", "regua")
        if t not in TIPOS_TRASEIRA:
            errs.append(f"traseira[{i}]: tipo '{t}' desconhecido (use: {', '.join(sorted(TIPOS_TRASEIRA))})")
            continue
        if not isinstance(c.get("u"), int) or not (1 <= c["u"] <= nu):
            errs.append(f"traseira[{i}]: 'u' inválido")

    by_u = {c["u"]: c for c in cfg.get("unidades", []) if isinstance(c.get("u"), int)}
    for i, cb in enumerate(cfg.get("cabos", [])):
        for k in ("de", "para"):
            c = by_u.get(cb.get(k))
            if not c:
                errs.append(f"cabos[{i}].{k}: não há equipamento começando em U{cb.get(k)}")
            elif c.get("tipo") not in COM_PORTAS:
                errs.append(f"cabos[{i}].{k}: '{c.get('nome', c.get('tipo'))}' não tem portas para cabos")
    return errs, warns


def occupancy(cfg):
    used = sum((c.get("h") or default_h(c)) for c in cfg.get("unidades", []))
    return used, int(cfg["rack"]["u"]) - used


def fmt_mm(v):
    s = f"{v:g}".replace(".", ",")
    return s


def b64(p):
    return base64.b64encode(Path(p).read_bytes()).decode()


def esc(s):
    return html.escape(str(s), quote=True)


def build(cfg, offline):
    r = cfg["rack"]
    nu = int(r["u"])
    cliente = cfg.get("cliente", "").strip()
    nome = r.get("nome") or f"Rack {nu}U"
    local = r.get("local", "").strip()
    marca = " ".join(x for x in (r.get("marca", ""), r.get("modelo", "")) if x).strip()
    used, free = occupancy(cfg)
    dim = f"{fmt_mm(r['largura'])} × {fmt_mm(r['altura'])} × {fmt_mm(r['profundidade'])} mm"

    title = f"{cliente} {nome}".strip()
    eyebrow = "Projeto de montagem" + (f" · {cliente}" if cliente else "")
    sub = f"Esboço 3D do rack{(' ' + marca) if marca else ''} de {nu}U, com cada equipamento na sua posição."
    if local:
        sub += f" Instalação: {local}."

    facts = []
    if cliente:
        facts.append(("Cliente", cliente))
    if local:
        facts.append(("Local", local))
    if marca:
        facts.append(("Marca", marca))
    facts += [("Externas L × A × P", dim),
              ("Útil · padrão", f"{nu}U · 19″"),
              ("Ocupação", f"{used}U em uso · {free}U livres")]
    facts_html = "\n".join(
        f"      <div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>" for k, v in facts)

    if offline:
        three = "<script>" + (ASSETS / "vendor" / "three.r128.min.js").read_text() + "</script>"
    else:
        three = '<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>'

    cfg_js = json.dumps(cfg, ensure_ascii=False).replace("</", "<\\/")
    page = (ASSETS / "template.html").read_text()
    repl = {
        "{{TITLE}}": esc(title), "{{EYEBROW}}": esc(eyebrow), "{{RACK_NOME}}": esc(nome),
        "{{SUB}}": esc(sub), "{{FACTS}}": facts_html,
        "{{LOGO_CLARO}}": b64(ASSETS / "logo-ctech-claro.png"),
        "{{LOGO_ESCURO}}": b64(ASSETS / "logo-ctech-escuro.png"),
        "{{THREE_TAG}}": three,
    }
    for k, v in repl.items():
        page = page.replace(k, v)
    page = page.replace("/*__CONFIG__*/null", cfg_js)
    return page, title


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("-o", "--out", default="rack.html")
    ap.add_argument("--offline", action="store_true", help="embute o three.js (para renderizar sem internet)")
    ap.add_argument("--print-title", action="store_true")
    a = ap.parse_args()

    cfg = json.loads(Path(a.config).read_text())
    errs, warns = validate(cfg)
    for w in warns:
        print("AVISO:", w, file=sys.stderr)
    if errs:
        for e in errs:
            print("ERRO:", e, file=sys.stderr)
        sys.exit(1)
    page, title = build(cfg, a.offline)
    Path(a.out).write_text(page)
    used, free = occupancy(cfg)
    print(f"ok: {a.out} · título '{title}' · {used}U em uso, {free}U livres")


if __name__ == "__main__":
    main()
