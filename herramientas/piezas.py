"""Generador de piezas de LinkedIn para Prospecto B2B (pb) y APaCHe Studio (ap).

Uso (desde la raíz del repo, tras `npm i` en herramientas/):
  python3 herramientas/piezas.py carrusel spec.json carpeta_salida   -> 1.png..N.png + carrusel.pdf
  python3 herramientas/piezas.py clip spec.json salida.mp4 [vista.png] -> clip de 8 s (1080x1350, 30 fps)
  python3 herramientas/piezas.py banco                               -> vista de todas las animaciones (banco.png)

Texto: **palabras** se resaltan. Animaciones: ruta dentro de lottie/ sin .json (p. ej. "prospecto/binoculares-busqueda").
Ver herramientas/README.md para el formato de cada tipo de lámina.
"""
import sys, os, json, base64, html, re, shutil, subprocess, colorsys
from playwright.sync_api import sync_playwright

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NM = os.path.join(RAIZ, "herramientas", "node_modules")
LW = open(os.path.join(NM, "lottie-web/build/player/lottie_svg.min.js")).read()

def _font(pkg, fam, w):
    d = base64.b64encode(open(f"{NM}/@fontsource/{pkg}/files/{pkg}-latin-{w}-normal.woff2", "rb").read()).decode()
    return f"@font-face{{font-family:'{fam}';src:url(data:font/woff2;base64,{d}) format('woff2');font-weight:{w}}}"
FONTS = "".join(_font(p, f, w) for p, f, w in [("space-grotesk","SG",400),("space-grotesk","SG",700),("inter","IN",400),("inter","IN",600),("jetbrains-mono","JB",400),("jetbrains-mono","JB",700)])

MARCAS = {
 "pb": dict(bg="#F6F7F2", fg="#1F2633", dark="#1F2633", acc="#5CF04A", acc2="#2A2AFF", panel="#FFFFFF", sub="#2A2AFF",
            lottie=["#2A2AFF", "#5CF04A", "#1F2633", "#9AA3B5"], tinta="#1F2633", web="prospectob2b.com"),
 "ap": dict(bg="#0F0F0F", fg="#EDEAE6", dark="#0F0F0F", acc="#FA3E9B", acc2="#0029B8", panel="#EDEAE6", sub="#8AA0FF",
            lottie=["#FA3E9B", "#0029B8", "#8AA0FF", "#0F0F0F"], tinta="#0F0F0F", web="apachestudio.mx/blog"),
}
def rgb(h): return [int(h[i:i+2], 16)/255 for i in (1, 3, 5)]
def esc(t): return re.sub(r"\*\*(.+?)\*\*", r'<span class="hl">\1</span>', html.escape(str(t)))

# ---------- Lottie ----------
def _colores(d):
    out = {}
    def walk(o):
        if isinstance(o, dict):
            if o.get("ty") in ("fl", "st", "gf"):
                k = o.get("c", {}).get("k")
                if isinstance(k, list) and len(k) >= 3 and isinstance(k[0], (int, float)):
                    t = tuple(round(x, 3) for x in k[:3]); out[t] = out.get(t, 0) + 1
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    walk(d); return out

def recolor(d, marca):
    """Pasa la animación a la paleta de la marca: negros -> tinta, blancos y tonos piel se conservan,
    el resto de colores (por frecuencia) -> acentos de la marca."""
    M = MARCAS[marca]; acc = [rgb(c) for c in M["lottie"]]; tinta = rgb(M["tinta"])
    mapa = {}; i = 0
    for c, _ in sorted(_colores(d).items(), key=lambda x: -x[1]):
        h, l, s = colorsys.rgb_to_hls(*c)
        if l < 0.18: mapa[c] = tinta; continue
        if l > 0.88 or s < 0.12: continue                      # blancos y grises
        if 0.02 < h < 0.11 and 0.55 < l < 0.85 and s > 0.3: continue   # tonos piel
        mapa[c] = acc[i % len(acc)]; i += 1
    def walk(o):
        if isinstance(o, dict):
            if o.get("ty") in ("fl", "st"):
                k = o.get("c", {}).get("k")
                if isinstance(k, list) and len(k) >= 3 and isinstance(k[0], (int, float)):
                    t = tuple(round(x, 3) for x in k[:3])
                    if t in mapa: o["c"]["k"] = list(mapa[t]) + k[3:4]
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    walk(d); return d

def cargar_lottie(nombre, marca):
    return recolor(json.load(open(os.path.join(RAIZ, "lottie", nombre + ".json"))), marca)

def lottie_js(anims):
    js = LW + "\nwindow.LA={};"
    for i, d in anims.items():
        js += f"window.LA['{i}']=lottie.loadAnimation({{container:document.getElementById('{i}'),renderer:'svg',loop:false,autoplay:false,animationData:{json.dumps(d)}}});"
    js += "window.lframe=(id,f)=>{const a=window.LA[id];const n=Math.max(1,Math.floor(a.totalFrames)-1);a.goToAndStop(((f%n)+n)%n,true);};"
    return f"<script>{js}</script>"

# ---------- Estilos ----------
def css(m):
    M = MARCAS[m]; pb = m == "pb"
    sombra = f"box-shadow:10px 10px 0 {M['tinta']};border:3px solid {M['tinta']};" if pb else "border-radius:20px;"
    return FONTS + f"""*{{margin:0;box-sizing:border-box}}body{{width:1080px;height:1350px;overflow:hidden;font-family:'IN'}}
.s{{width:1080px;height:1350px;padding:84px 84px 170px;position:relative;display:flex;flex-direction:column;background:{M['bg']};color:{M['fg']}}}
.s.inv{{background:{M['panel'] if not pb else M['dark']};color:{M['dark'] if not pb else '#fff'}}}
.marca{{display:flex;align-items:center;justify-content:space-between;font-family:'SG';font-weight:700;font-size:30px}}
.logo{{display:flex;align-items:center;gap:14px}}
.pbx{{width:52px;height:52px;background:{M['acc']};border:3px solid currentColor;box-shadow:4px 4px 0 currentColor;display:grid;place-items:center;font-family:'JB';font-size:20px;color:{M['tinta']}}}
.b2b{{color:#2A2AFF}}.inv .b2b{{color:#5CF04A}}.k{{font-family:'JB';font-size:24px;font-weight:700;background:{M['acc']};color:{M['tinta']};padding:4px 10px}}
.mid{{flex:1;display:flex;flex-direction:column;justify-content:center}}
.tag{{font-family:'JB';font-weight:700;font-size:26px;letter-spacing:2px;color:{M['sub']}}}
.inv .tag{{color:{M['acc'] if pb else M['acc2']}}}
h1{{font-family:'SG';font-weight:700;font-size:92px;line-height:1.0;letter-spacing:-3px;margin-top:22px}}
h2{{font-family:'SG';font-weight:700;font-size:76px;line-height:1.04;letter-spacing:-2px;margin-top:20px}}
.hl{{background:{M['acc']};color:{M['tinta']};padding:0 10px;box-decoration-break:clone;-webkit-box-decoration-break:clone}}
.inv .hl{{background:{M['acc'] if pb else M['dark']};color:{M['tinta'] if pb else M['panel']}}}
.big{{font-family:'SG';font-weight:700;font-size:240px;line-height:.9;letter-spacing:-10px;color:{M['acc']}}}
.lead{{font-size:36px;line-height:1.35;margin-top:28px;opacity:.88}}
.src{{font-family:'JB';font-size:20px;opacity:.65;margin-top:30px}}
.panel{{background:{M['panel']};{sombra}overflow:hidden;position:relative}}
.lt{{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%)}}
.foot{{position:absolute;left:84px;right:84px;bottom:60px;display:flex;justify-content:space-between;font-family:'JB';font-size:24px;opacity:.72}}
.prog{{position:absolute;left:84px;right:84px;bottom:108px;height:6px;background:rgba(127,127,127,.25)}} .prog i{{display:block;height:6px;background:{M['acc'] if not pb else M['acc2']}}}
.row{{display:flex;align-items:center;gap:22px;margin-top:36px;font-size:38px}} .lab{{width:280px;font-family:'SG';font-weight:700}}
.bar{{height:80px;background:{M['acc2']};{'border:3px solid '+M['tinta']+';box-shadow:6px 6px 0 '+M['tinta'] if pb else 'border-radius:8px'};display:flex;align-items:center;justify-content:flex-end;padding-right:16px;color:#fff;font-family:'JB';font-weight:700;font-size:28px;white-space:nowrap}}
.pill{{display:inline-block;font-family:'SG';font-weight:700;font-size:50px;border:3px solid currentColor;padding:10px 22px;margin:10px 0}} .pill.on{{background:{M['acc']};color:{M['tinta']};border-color:{M['tinta']}}}
.plus{{font-family:'SG';font-size:56px;font-weight:700;color:{M['acc2'] if pb else M['acc']};margin:0 10px}}
.chk{{display:flex;gap:26px;align-items:center;font-size:42px;margin-top:36px}}
.box{{width:56px;height:56px;background:{M['acc']};color:{M['tinta']};display:grid;place-items:center;font-family:'JB';font-weight:700;font-size:30px;flex:none;{'border:3px solid '+M['tinta'] if pb else 'border-radius:8px'}}}
.cards{{display:flex;gap:24px;margin-top:56px}} .card{{flex:1;background:{M['panel']};color:{M['tinta']};{sombra}padding:30px 26px;height:460px;display:flex;flex-direction:column;justify-content:space-between}}
.card em{{font-family:'JB';font-style:normal;font-size:22px;color:{M['acc2']}}} .card b{{font-family:'SG';font-weight:700;font-size:56px}} .card span{{font-size:30px;line-height:1.35}}
.v{{display:flex;gap:26px;align-items:center;padding:34px;font-family:'SG';font-weight:700;font-size:46px;line-height:1.1;margin-top:28px;{'' if pb else 'border-radius:14px;'}}}
.v b{{font-family:'JB';font-size:56px;flex:none;width:70px}}
.st{{display:flex;gap:28px;align-items:flex-start;margin-top:34px}} .st b{{font-family:'JB';font-size:28px;background:{M['acc']};color:{M['tinta']};padding:8px 14px;flex:none}} .st span{{font-size:40px;line-height:1.3}}
.cmp{{display:flex;gap:30px;margin-top:46px}} .col{{flex:1}} .col h3{{font-family:'JB';font-size:24px;font-weight:400;opacity:.8;margin-bottom:14px}}
.br{{display:flex;align-items:center;gap:16px;margin-top:16px;font-family:'SG';font-weight:700;font-size:30px;white-space:nowrap}} .br i{{display:block;height:58px;{'' if pb else 'border-radius:6px'}}}
.url{{font-family:'JB';font-size:32px;background:{M['acc']};color:{M['tinta']};padding:18px 22px;margin-top:40px;display:inline-block;align-self:flex-start}}
.chips{{display:flex;gap:16px;flex-wrap:wrap;margin-top:34px}} .chip{{font-family:'SG';font-weight:700;font-size:32px;background:{M['acc']};color:{M['tinta']};padding:10px 18px;{'border:3px solid '+M['tinta']+';box-shadow:5px 5px 0 '+M['tinta'] if pb else 'border-radius:8px'}}}
"""

def cabecera(m, kicker=""):
    if m == "pb":
        return '<div class="marca"><div class="logo"><div class="pbx">PB</div>Prospecto<span class="b2b">B2B</span></div>' + (f'<span class="k">{esc(kicker)}</span>' if kicker else "") + "</div>"
    return f'<div class="marca" style="font-family:JB;font-weight:400;font-size:26px"><span class="k">{esc(kicker or "APaCHe")}</span><span>@apachestudio.mx</span></div>'

# ---------- Láminas ----------
def lamina(m, L, n, tot, anims):
    M = MARCAS[m]; t = L["tipo"]; inv = L.get("invertida", t in ("portada", "cierre") and m == "pb")
    tag = f'<div class="tag">{esc(L.get("tag",""))}</div>' if L.get("tag") else ""
    tit = lambda cls="h2": f'<{cls[:2]}>{esc(L["titulo"])}</{cls[:2]}>' if L.get("titulo") else ""
    lead = f'<p class="lead">{esc(L["texto"])}</p>' if L.get("texto") else ""
    if t == "portada":
        ilu = ""
        if L.get("lottie"):
            i = f"l{n}"; anims[i] = (L["lottie"], L.get("frame", 0.85))
            ilu = f'<div class="panel" style="height:520px;margin-bottom:46px"><div id="{i}" class="lt" style="width:{L.get("escala",900)}px;height:{L.get("escala",900)}px"></div></div>'
        num = f'<div class="big">{esc(L["numero"])}</div>' if L.get("numero") else ""
        body = ilu + tag + num + f'<h1 style="font-size:{L.get("tam", 84 if ilu else 92)}px">{esc(L["titulo"])}</h1>' + lead
    elif t == "ilustracion":
        i = f"l{n}"; anims[i] = (L["lottie"], L.get("frame", 0.85))
        body = f'<div class="panel" style="height:560px;margin-bottom:46px"><div id="{i}" class="lt" style="width:{L.get("escala",900)}px;height:{L.get("escala",900)}px"></div></div>' + tag + tit() + lead
    elif t == "barras":
        mx = max(v for _, v in L["barras"])
        filas = "".join(f'<div class="row"><span class="lab">{esc(a)}</span><div class="bar" style="width:{max(v/mx*560,190):.0f}px">{esc(L.get("formato","{v} %").format(v=str(v).replace(".",",")))}</div></div>' for a, v in L["barras"])
        body = tag + tit() + filas + lead + (f'<div class="src">Fuente: {esc(L["fuente"])}</div>' if L.get("fuente") else "")
    elif t == "formula":
        d = L.get("destacado")
        bl = f'<span class="plus">+</span>'.join(f'<span class="pill{" on" if b == d else ""}">{esc(b)}</span>' for b in L["bloques"])
        body = tag + tit() + f'<div style="margin-top:50px;line-height:2.4">{bl}</div>' + lead
    elif t == "checklist":
        body = tag + tit() + "".join(f'<div class="chk"><div class="box">✓</div>{esc(x)}</div>' for x in L["items"]) + lead
    elif t == "tarjetas":
        body = tag + tit() + '<div class="cards">' + "".join(f'<div class="card"><em>{esc(a)}</em><b>{esc(b)}</b><span>{esc(c)}</span></div>' for a, b, c in L["tarjetas"]) + "</div>"
    elif t == "mito":
        mal = f'background:rgba(127,127,127,.18)'; bien = f'background:{M["panel"]};color:{M["tinta"]};' + ("border:3px solid "+M["tinta"]+";box-shadow:8px 8px 0 "+M["tinta"] if m=="pb" else "")
        body = tag + f'<div class="v" style="{mal}"><b style="color:{M["acc"] if m=="ap" else "#E5484D"}">✗</b>{esc(L["mito"])}</div><div class="v" style="{bien}"><b style="color:{M["acc2"]}">✓</b>{esc(L["realidad"])}</div>' + lead
    elif t == "pasos":
        body = tag + tit() + "".join(f'<div class="st"><b>{i:02d}</b><span>{esc(x)}</span></div>' for i, x in enumerate(L["pasos"], 1)) + lead
    elif t == "comparacion":
        def col(c):
            mx = max(v for _, v, _ in c["barras"])
            return f'<div class="col"><h3>{esc(c["titulo"])}</h3>' + "".join(f'<div class="br"><i style="width:{v/mx*230:.0f}px;background:{[M["acc"],M["acc2"]][k%2]}"></i>{esc(txt)}</div>' for k, (_, v, txt) in enumerate(c["barras"])) + "</div>"
        body = tag + tit() + f'<div class="cmp">{col(L["izq"])}{col(L["der"])}</div>' + (f'<div class="src">{esc(L["nota"])}</div>' if L.get("nota") else "")
    elif t == "cierre":
        body = tag + f'<h1 style="font-size:{L.get("tam",80)}px">{esc(L["titulo"])}</h1>' + (f'<div class="url">{esc(L["url"])}</div>' if L.get("url") else "") + lead
    else:
        raise ValueError("tipo de lámina desconocido: " + t)
    nav = f'{n}/{tot} · desliza →' if n < tot else 'guárdalo'
    return f'<div class="s{" inv" if inv else ""}">{cabecera(m, L.get("kicker",""))}<div class="mid">{body}</div><div class="prog"><i style="width:{n/tot*100:.0f}%"></i></div><div class="foot"><span>{M["web"]}</span><span>{nav}</span></div></div>'

def carrusel(spec, out):
    m = spec["marca"]; os.makedirs(out, exist_ok=True); tot = len(spec["laminas"]); rutas = []
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1350})
        for n, L in enumerate(spec["laminas"], 1):
            anims = {}; cuerpo = lamina(m, L, n, tot, anims)
            datos = {i: cargar_lottie(nom, m) for i, (nom, _) in anims.items()}
            pg.set_content(f"<html><head><style>{css(m)}</style></head><body>{cuerpo}{lottie_js(datos) if datos else ''}</body></html>")
            pg.wait_for_timeout(500)
            for i, (_, fr) in anims.items():
                pg.evaluate(f"lframe('{i}', Math.floor(window.LA['{i}'].totalFrames*{fr}))")
            pg.wait_for_timeout(200); r = os.path.join(out, f"{n}.png"); pg.screenshot(path=r); rutas.append(r)
        b.close()
    from PIL import Image
    ims = [Image.open(r).convert("RGB") for r in rutas]
    ims[0].save(os.path.join(out, "carrusel.pdf"), save_all=True, append_images=ims[1:], resolution=100)
    print("ok", out, len(rutas), "láminas")

# ---------- Clip ----------
def clip(spec, out, vista=None, fps=30, dur=8):
    m = spec["marca"]; M = MARCAS[m]; d = cargar_lottie(spec["lottie"], m)
    chips = "".join(f'<span class="chip" id="c{i}" style="opacity:0">{esc(c)}</span>' for i, c in enumerate(spec.get("chips", [])))
    cuerpo = f"""<div class="s" style="padding-bottom:120px">{cabecera(m, spec.get('kicker',''))}
    <div class="panel" style="height:{spec.get('alto_panel',560)}px;margin-top:40px"><div id="lt" class="lt" style="width:{spec.get('escala',1000)}px;height:{spec.get('escala',1000)}px"></div></div>
    <div id="tx" style="opacity:0;margin-top:50px"><div class="tag">{esc(spec.get('tag',''))}</div><h2 style="font-size:{spec.get('tam',76)}px">{esc(spec['titulo'])}</h2></div>
    <div class="chips">{chips}</div>
    <div class="foot" style="bottom:50px"><span>{esc(spec.get('pie_izq', M['web']))}</span><span>{esc(spec.get('pie_der',''))}</span></div></div>"""
    n = len(spec.get("chips", []))
    js = f"""const ease=x=>x<0?0:x>1?1:1-Math.pow(1-x,3);const span=(t,a,b)=>ease((t-a)/(b-a));
    function show(id,t,a,b,dy){{const e=document.getElementById(id);const k=Math.min(span(t,a,b),1-span(t,{dur-0.5},{dur}));e.style.opacity=k;e.style.transform=`translateY(${{(1-span(t,a,b))*dy}}px)`;}}
    window.set=function(t){{lframe('lt',Math.floor(t*30));show('tx',t,0.6,1.4,40);for(let i=0;i<{n};i++)show('c'+i,t,2.4+i*0.5,2.8+i*0.5,20);}}"""
    fr = out + "_frames"; shutil.rmtree(fr, ignore_errors=True); os.makedirs(fr)
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1350})
        pg.set_content(f"<html><head><style>{css(m)}</style></head><body>{cuerpo}{lottie_js({'lt': d})}<script>{js}</script></body></html>"); pg.wait_for_timeout(600)
        for i in range(fps*dur):
            pg.evaluate(f"set({i/fps})"); pg.screenshot(path=f"{fr}/{i:04d}.jpg", type="jpeg", quality=92)
            if vista and i == int(fps*dur*0.6): pg.screenshot(path=vista)
        b.close()
    subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate",str(fps),"-i",f"{fr}/%04d.jpg","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-movflags","+faststart",out], check=True)
    shutil.rmtree(fr); print("ok", out)

def banco(out="banco.png"):
    import glob
    fs = sorted(glob.glob(os.path.join(RAIZ, "lottie/*/*.json")))
    A = {f"a{i}": json.load(open(f)) for i, f in enumerate(fs)}
    cel = "".join(f'<div style="width:300px;height:330px;display:inline-block;vertical-align:top;font:14px sans-serif;text-align:center"><div id="a{i}" style="width:300px;height:300px;background:#fff"></div>{os.path.relpath(f, os.path.join(RAIZ,"lottie"))[:-5]}</div>' for i, f in enumerate(fs))
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 2400, "height": 1000})
        pg.set_content(f'<html><body style="margin:0;width:2400px">{cel}{lottie_js(A)}</body></html>'); pg.wait_for_timeout(1500)
        for k in A: pg.evaluate(f"lframe('{k}',Math.floor(window.LA['{k}'].totalFrames*0.8))")
        pg.screenshot(path=out, full_page=True); b.close()
    print("ok", out)

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "carrusel": carrusel(json.load(open(sys.argv[2])), sys.argv[3])
    elif cmd == "clip": clip(json.load(open(sys.argv[2])), sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None)
    elif cmd == "banco": banco(*(sys.argv[2:3]))
