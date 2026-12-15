"""Dashboard del taller de Numero5: genera el HTML desde vertebra_taller.

El mismo HTML sirve en tres sitios:
- servidor local FastAPI, en /dashboard;
- Render (carpeta taller-dashboard/, lista para desplegar);
- Apps Script (se pega como Index.html y doGet lo sirve).
Sin secretos: solo nombres, capas y estados.
"""
import html
import json
from dataclasses import asdict

from vertebra_taller import FLUJOS, PIEZAS, POR_ID, bloqueadas, listas

COLORES = {
    "funciona": "#1d9e75",
    "creada": "#378add",
    "pendiente_clave": "#ef9f27",
    "pendiente_verificar": "#ef9f27",
    "sin_proyecto": "#888780",
    "aparcado": "#d85a30",
}


def _tarjeta(p) -> str:
    color = COLORES.get(p.estado, "#888780")
    extra = ""
    if p.bloqueo:
        extra += f'<p class="bloqueo">{html.escape(p.bloqueo)}</p>'
    if p.siguiente_paso:
        extra += f'<p class="siguiente">→ {html.escape(p.siguiente_paso)}</p>'
    return f"""
    <article class="pieza" data-capa="{p.capa}" data-estado="{p.estado}">
      <header><h3>{html.escape(p.nombre)}</h3>
      <span class="estado" style="background:{color}">{p.estado}</span></header>
      <p>{html.escape(p.rol)}</p>{extra}
    </article>"""


def generar_html() -> str:
    capas = sorted({p.capa for p in PIEZAS})
    botones = "".join(
        f'<button onclick="filtrar(\'{c}\')">{c}</button>' for c in ["todas", *capas]
    )
    secciones = ""
    for capa in capas:
        tarjetas = "".join(_tarjeta(p) for p in PIEZAS if p.capa == capa)
        secciones += f'<section><h2>{capa}</h2><div class="rejilla">{tarjetas}</div></section>'
    flujos = "".join(
        f"""<article class="flujo"><h3>{html.escape(f.nombre)}</h3>
        <p class="cadena">{' → '.join(html.escape(POR_ID[i].nombre.split(' (')[0]) for i in f.pasos)}</p>
        <p>{html.escape(f.para_que)}</p>
        <p class="ejemplo">Ejemplo: {html.escape(f.ejemplo)}</p></article>"""
        for f in FLUJOS
    )
    return f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Taller de Numero5 — ordenador en la nube por piezas</title>
<style>
 body{{font-family:system-ui,sans-serif;margin:0;background:#0f1420;color:#e8ecf4}}
 main{{max-width:1100px;margin:auto;padding:24px}}
 h1{{font-size:28px}} .sub{{color:#9fb0c9}}
 .cifras{{display:flex;gap:12px;flex-wrap:wrap;margin:18px 0}}
 .cifra{{background:#1a2233;border-radius:12px;padding:14px 20px}}
 .cifra b{{font-size:26px;display:block}}
 nav button{{background:#1a2233;color:#e8ecf4;border:1px solid #2c3a55;
   border-radius:999px;padding:6px 14px;margin:0 6px 8px 0;cursor:pointer}}
 .rejilla{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:12px}}
 .pieza,.flujo{{background:#1a2233;border-radius:12px;padding:14px}}
 .pieza header{{display:flex;justify-content:space-between;gap:8px;align-items:start}}
 .pieza h3,.flujo h3{{margin:0 0 8px;font-size:16px}}
 .estado{{color:#0f1420;font-size:11px;font-weight:700;border-radius:999px;padding:3px 9px;white-space:nowrap}}
 .bloqueo{{color:#f0b35e}} .siguiente,.ejemplo{{color:#9fb0c9}} .cadena{{color:#7fd1ae;font-weight:600}}
 footer{{color:#9fb0c9;margin:28px 0 8px;font-size:13px}}
</style></head><body><main>
<h1>🤖 Taller de Numero5</h1>
<p class="sub">Un ordenador en la nube por piezas, vertebrado por Python.
Sin secretos en esta página: solo nombres y estados.</p>
<div class="cifras">
 <div class="cifra"><b>{len(PIEZAS)}</b>piezas</div>
 <div class="cifra"><b>{len(listas())}</b>funcionando</div>
 <div class="cifra"><b>{len(bloqueadas())}</b>con bloqueo o pendiente</div>
 <div class="cifra"><b>{len(FLUJOS)}</b>sinergias</div>
</div>
<nav>{botones}</nav>
{secciones}
<section><h2>Sinergias</h2><div class="rejilla">{flujos}</div></section>
<footer>Generado desde vertebra_taller.py · Numero5, aprendiz de I+D de la colonia</footer>
</main><script>
function filtrar(capa){{
 document.querySelectorAll('.pieza').forEach(el=>{{
  el.style.display=(capa==='todas'||el.dataset.capa===capa)?'':'none';}});
 document.querySelectorAll('section').forEach(s=>{{
  const visibles=[...s.querySelectorAll('.pieza')].some(e=>e.style.display!=='none');
  if(s.querySelector('.pieza')) s.style.display=visibles?'':'none';}});
}}
</script></body></html>"""


if __name__ == "__main__":
    import pathlib
    salida = pathlib.Path(__file__).with_name("dashboard.html")
    salida.write_text(generar_html(), encoding="utf-8")
    datos = pathlib.Path(__file__).with_name("dashboard-datos.json")
    datos.write_text(json.dumps(
        {"piezas": [asdict(p) for p in PIEZAS],
         "flujos": [asdict(f) for f in FLUJOS]},
        ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"dashboard generado: {salida} ({salida.stat().st_size} bytes)")
