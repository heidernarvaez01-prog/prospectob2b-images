from playwright.sync_api import sync_playwright
CSS="""*{margin:0;box-sizing:border-box}body{width:1080px;height:1350px;font-family:'DejaVu Sans Mono',monospace;color:#1F2633}
.s{width:1080px;height:1350px;padding:90px;display:flex;flex-direction:column;position:relative;background:#F6F7F2}
.s.dark{background:#1F2633;color:#fff}.s.blue{background:#2A2AFF;color:#fff}
.logo{display:flex;align-items:center;gap:18px;font-weight:700;font-size:34px}
.pb{width:64px;height:64px;background:#5CF04A;border:3px solid #1F2633;box-shadow:5px 5px 0 #1F2633;display:grid;place-items:center;color:#1F2633;font-size:26px}
.dark .pb,.blue .pb{border-color:#fff;box-shadow:5px 5px 0 #fff}
.b2b{color:#2A2AFF}.dark .b2b{color:#5CF04A}.blue .b2b{color:#5CF04A}
.mid{flex:1;display:flex;flex-direction:column;justify-content:center;padding-bottom:80px}.tag{display:inline-block;background:#5CF04A;color:#1F2633;border:3px solid #1F2633;padding:8px 18px;font-size:28px;font-weight:700;align-self:flex-start}
h1{font-size:100px;line-height:1.05;margin-top:40px;letter-spacing:-2px}
h2{font-size:84px;line-height:1.1;margin-top:40px}
p{font-size:44px;line-height:1.4;margin-top:36px;font-family:'DejaVu Sans',sans-serif}
.big{font-size:220px;font-weight:700;line-height:1;margin-top:60px;color:#2A2AFF}.dark .big{color:#5CF04A}
.hl{background:#5CF04A;color:#1F2633;padding:0 10px}
.foot{position:absolute;bottom:80px;left:90px;right:90px;display:flex;justify-content:space-between;font-size:28px;opacity:.85}
.card{border:3px solid #1F2633;box-shadow:8px 8px 0 #1F2633;background:#fff;padding:44px;margin-top:50px;font-size:42px;line-height:1.5;font-family:'DejaVu Sans',sans-serif;color:#1F2633}
.sq{width:1080px;height:1080px}"""
def slide(body,cls="",n=None,tot=None,sq=False):
    f=f'<div class="foot"><span>prospectob2b.com</span><span>{f"{n}/{tot} →" if n and n<tot else ""}</span></div>'
    return f'<html><head><style>{CSS}</style></head><body{" style=height:1080px" if sq else ""}><div class="s {cls}{" sq" if sq else ""}"><div class="logo"><div class="pb">PB</div>Prospecto<span class="b2b">B2B</span></div><div class="mid">{body}</div>{f}</div></body></html>'
car=[
 ("dark",'<span class="tag">BASES DE DATOS B2B</span><h1>¿Vas a comprar una base de 5.000 contactos?</h1><p>Haz esta cuenta antes de pagar.</p>'),
 ("",'<span class="tag">1. REBOTES</span><h2>Una parte ya no trabaja ahí</h2><p>La gente cambia de empresa y de cargo. Las bases envejecen cada mes, y cada correo que rebota le resta reputación a tu dominio.</p>'),
 ("",'<span class="tag">2. EL CARGO EQUIVOCADO</span><h2>Volumen no es igual a decisores</h2><p>Muchos contactos no deciden la compra. Les escribes a personas que no pueden decirte que sí.</p>'),
 ("",'<span class="tag">3. SPAM</span><h2>Envíos masivos = <span class="hl">bandeja de spam</span></h2><p>Si envías desde tu dominio principal, también pueden dejar de llegarle tus correos a tus clientes actuales.</p>'),
 ("blue",'<span class="tag">LO QUE SÍ FUNCIONA</span><h2>Menos contactos, mejor elegidos</h2><div class="card">✔ Cliente ideal definido con datos<br>✔ Decisores verificados<br>✔ Dominios preparados para enviar<br>✔ Mensaje sobre su problema, no tu producto</div>'),
 ("dark",'<span class="tag">PROSPECTO B2B</span><h1>No vendemos bases. Entregamos <span class="hl">reuniones</span>.</h1><p>Calcula cuánto vale una reunión para tu negocio en prospectob2b.com</p>'),
]
singles={
 "perfil-presentacion":("dark",'<span class="tag">DATOS PARA VENTAS</span><h1>El problema no es la falta de datos.</h1><p>Es que nadie los convierte en una acción concreta.</p><p style="font-size:30px;margin-top:60px">— Heider Narváez · Fundador de Prospecto B2B</p>'),
 "pagina-lanzamiento":("",'<span class="tag">LANZAMIENTO</span><h1 style="font-size:80px">No vendemos bases de datos.<br><span class="hl">Entregamos reuniones.</span></h1><div class="card">→ Cliente ideal definido con datos<br>→ Decisores verificados<br>→ Reunión agendada + ficha del prospecto<br><b>Desde USD 45 por reunión · México, Colombia y LATAM</b></div>'),
}
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1080,'height':1350})
    for i,(c,h) in enumerate(car,1):
        pg.set_content(slide(h,c,i,len(car))); pg.wait_for_timeout(100); pg.screenshot(path=f"bases-{i}.png")
    for k,(c,h) in singles.items():
        pg.set_content(slide(h,c)); pg.wait_for_timeout(100); pg.screenshot(path=f"{k}.png")
    b.close()
