"""Láminas de APaCHe Studio (1080x1350), estilo de marca: negro, rosa, azul, crema, tipografía mono.
Uso: python3 apache/generador_apache.py salida.png KICKER "LINEA 1" "LINEA RESALTADA" "para tu negocio" "esta semana" [tema]
tema: oscuro (default) | claro | rosa
"""
import sys
from playwright.sync_api import sync_playwright

TEMAS = {
    "oscuro": dict(bg="#0F0F0F", fg="#EDEAE6", acc="#FA3E9B", hlfg="#0F0F0F", sub="#8AA0FF", box="#EDEAE6", boxfg="#0F0F0F", boxlab="#0029B8"),
    "claro": dict(bg="#EDEAE6", fg="#0F0F0F", acc="#0F0F0F", hlfg="#EDEAE6", sub="#0029B8", box="#0F0F0F", boxfg="#EDEAE6", boxlab="#FA3E9B"),
    "rosa": dict(bg="#FA3E9B", fg="#0F0F0F", acc="#0F0F0F", hlfg="#EDEAE6", sub="#0F0F0F", box="#0029B8", boxfg="#EDEAE6", boxlab="#EDEAE6"),
}

def html(kicker, l1, l2, negocio, semana, t):
    c = TEMAS[t]
    return f"""<html><head><style>
*{{margin:0;box-sizing:border-box}}
body{{width:1080px;height:1350px;background:{c['bg']};color:{c['fg']};font-family:'DejaVu Sans Mono',monospace;position:relative;overflow:hidden}}
.top{{position:absolute;top:70px;left:72px;right:72px;display:flex;justify-content:space-between;align-items:center}}
.k{{background:{c['fg']};color:{c['bg']};font-size:34px;padding:2px 4px}}
.h{{font-size:30px}}
.t{{position:absolute;top:200px;left:72px;width:620px;font-size:58px;line-height:1.12;text-transform:uppercase}}
.t span.m{{background:{c['acc']};color:{c['hlfg']};box-decoration-break:clone;-webkit-box-decoration-break:clone;padding:0 4px}}
.deco{{position:absolute;right:-60px;top:560px;width:460px;height:120px;background:{c['acc']};transform:rotate(-18deg);border-radius:16px}}
.deco2{{position:absolute;right:-60px;top:740px;width:400px;height:70px;background:#0029B8;transform:rotate(-18deg);border-radius:14px}}
.n{{position:absolute;top:660px;left:72px;width:520px}}
.n b{{display:block;color:{c['sub']};font-size:28px;font-weight:normal;letter-spacing:1px}}
.n p{{font-family:'DejaVu Sans',sans-serif;font-size:40px;line-height:1.35;margin-top:14px}}
.box{{position:absolute;left:72px;top:1040px;width:520px;min-height:190px;background:{c['box']};color:{c['boxfg']};padding:26px 32px}}
.box b{{display:block;color:{c['boxlab']};font-size:26px;font-weight:normal}}
.box p{{font-size:29px;line-height:1.3;margin-top:12px}}
.f{{position:absolute;left:72px;bottom:52px;font-size:24px;opacity:.75}}
</style></head><body>
<div class="top"><span class="k">{kicker}</span><span class="h">@apachestudio.mx</span></div>
<div class="t">{l1} <span class="m">{l2}</span></div>
<div class="deco"></div><div class="deco2"></div>
<div class="n"><b>PARA TU NEGOCIO</b><p>{negocio}</p></div>
<div class="box"><b>ESTA SEMANA</b><p>{semana}</p></div>
<div class="f">Guía completa en apachestudio.mx/blog</div>
</body></html>"""

if __name__ == "__main__":
    out, kicker, l1, l2, negocio, semana = sys.argv[1:7]
    tema = sys.argv[7] if len(sys.argv) > 7 else "oscuro"
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1350})
        pg.set_content(html(kicker, l1, l2, negocio, semana, tema)); pg.wait_for_timeout(150)
        pg.screenshot(path=out); b.close()
