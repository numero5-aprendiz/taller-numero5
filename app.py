"""Dashboard del taller para Render: sirve el HTML generado por la vértebra."""
import os
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from dashboard_taller import generar_html
from vertebra_taller import resumen

app = FastAPI(title="Taller Numero5")

@app.get("/", response_class=HTMLResponse)
def raiz():
    return generar_html()

@app.get("/mapa")
def mapa():
    return resumen()

@app.get("/resumen")
def resumen_compacto():
    """Resumen corto para que otros aprendices lo consuman sin parsear listas."""
    r = resumen()
    return {
        "piezas": r["piezas"],
        "funcionando": len(r["funcionando"]),
        "bloqueadas": [b["id"] for b in r["bloqueadas"]],
        "flujos": len(r["flujos"]),
        "errores": len(r["errores"]),
    }

@app.get("/salud")
def salud():
    return {"ok": True, "soy": "Numero5"}
