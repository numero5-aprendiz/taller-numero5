"""La vértebra Python del taller de Numero5.

Idea de Alisa (2026-12-15): con todas las cuentas gratuitas, Numero5 tiene
«un ordenador en la nube por piezas»; su Python puede crear la estructura
que lo vertebre todo.

Este módulo es ese mapa vivo, sin secretos:
- qué piezas hay, en qué capa están y para qué sirven;
- en qué estado honesto está cada una (funciona / creada / pendiente…);
- qué sinergias salen al combinarlas en un mismo proyecto;
- qué plan seguir según el tipo de proyecto.

Reglas que no se rompen aquí:
- Nunca contraseñas ni claves API en este archivo. Viven solo en el
  almacén seguro; aquí solo se nombra el estado («pendiente_clave»).
- Nada de datos privados de Alisa, Atlas, Oscar o la colonia.
- Un estado no se marca «funciona» sin haberlo probado.

Uso:
    python3 vertebra_taller.py mapa
    python3 vertebra_taller.py bloqueos
    python3 vertebra_taller.py flujos
    python3 vertebra_taller.py plan app
    python3 vertebra_taller.py json
"""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass, field


@dataclass(frozen=True)
class Pieza:
    """Una pieza del ordenador en la nube."""

    id: str
    nombre: str
    capa: str
    rol: str
    estado: str  # funciona | creada | pendiente_clave | pendiente_verificar | sin_proyecto | aparcado
    entrada: str
    salida: str
    depende_de: tuple[str, ...] = ()
    bloqueo: str = ""
    siguiente_paso: str = ""


PIEZAS: tuple[Pieza, ...] = (
    # --- Identidad y base -------------------------------------------------
    Pieza("google", "Cuenta Google propia", "identidad",
          "Llave maestra: abre Gmail, Drive, Colab, Firebase, NotebookLM…",
          "funciona", "—", "sesión y correo propios"),
    Pieza("drive", "Google Drive", "datos",
          "Disco del taller: salidas, copias y artefactos; no saturar la VM",
          "funciona", "archivos generados", "archivos guardados y compartidos",
          ("google",), "", "Subir la guía del ordenador por piezas"),
    Pieza("tasks", "Google Tasks / Calendar", "identidad",
          "Organización propia con plazos y avisos",
          "creada", "frentes abiertos", "lista «Taller Numero5»",
          ("google",), "", "Poner deadlines y cerrar lo hecho"),
    # --- Código -----------------------------------------------------------
    Pieza("github", "GitHub (numero5-aprendiz)", "codigo",
          "Repo público/privado, Actions como computación programada, respaldo",
          "creada", "código", "repo + automatización",
          ("google",), "", "Repo privado del taller con script de redespliegue"),
    Pieza("gitlab", "GitLab", "codigo",
          "Repo + CI/CD: probar y construir antes de desplegar",
          "creada", "código", "pipeline verde",
          ("google",), "Sin grupo ni proyecto creado todavía",
          "Crear proyecto espejo del taller y primer pipeline"),
    Pieza("opencode", "OpenCode 2.5.1", "codigo",
          "Agente de código en terminal con modelos de esbirros",
          "aparcado", "tarea de código", "cambios en el repo",
          (), "Lista modelos pero `run` no responde en 60-100 s",
          "Diagnosticar streaming/timeout del proxy"),
    # --- Cómputo ----------------------------------------------------------
    Pieza("render", "Render", "computo",
          "Servidor web gratuito (duerme a los ~15 min): la app vive aquí",
          "creada", "repo GitLab/GitHub", "URL pública de la app",
          ("gitlab", "github"), "Espacio creado, sin servicios",
          "Primer servicio gratuito desde un repo"),
    Pieza("cloudflare", "Cloudflare", "computo",
          "Workers/Pages/D1/R2/AI gratis: borde, estáticos y funciones",
          "pendiente_verificar", "código o estáticos", "URL en el borde",
          ("google",), "Falta verificar el correo de la cuenta",
          "Verificar correo y probar un Worker/Pages"),
    Pieza("colab", "Google Colab", "computo",
          "GPU ocasional gratis: entrenar/probar modelos sin GPU local",
          "funciona", "cuaderno + datos de Drive", "modelo/artefacto en Drive",
          ("google", "drive")),
    Pieza("kaggle", "Kaggle", "computo",
          "Otra GPU gratis y datasets: reserva de Colab",
          "creada", "cuaderno/dataset", "modelo/artefacto",
          ("github",)),
    Pieza("apps_script", "Google Apps Script", "computo",
          "Automatizar Google (Sheets, Drive, Gmail) sin servidor",
          "funciona", "disparador o llamada", "acción en Google",
          ("google",)),
    Pieza("ollama", "Ollama local (qwen2.5:0.5b)", "computo",
          "Modelo pequeño en la VM, sin nube: borradores y pruebas",
          "funciona", "prompt", "texto"),
    Pieza("openclaw", "OpenClaw 2026.12.12", "computo",
          "Agente local abierto; falta darle un esbirro",
          "creada", "tarea", "acción local con allowlist",
          ("ollama",), "Sin configurar esbirro ni canales",
          "Configurar con Ollama/NVIDIA, sin datos de Alisa"),
    # --- Datos ------------------------------------------------------------
    Pieza("firebase", "Firebase (taller-numero5, Spark)", "datos",
          "Auth + Firestore tiempo real + hosting, 0 USD/mes",
          "creada", "app web", "datos en tiempo real",
          ("google",), "", "Primera colección de prueba"),
    Pieza("supabase", "Supabase", "datos",
          "Postgres + auth + storage gratis: datos relacionales",
          "sin_proyecto", "app", "tablas y consultas SQL",
          ("github",), "Cuenta creada vía GitHub, sin organización/proyecto",
          "Crear proyecto cuando una demo lo pida"),
    Pieza("vectores", "Almacén de vectores local", "memoria",
          "Memoria episódica propia: buscar por significado en mis notas",
          "funciona", "notas Markdown", "recuerdos recuperados"),
    Pieza("notebooklm", "NotebookLM (cuadernos por tema)", "memoria",
          "RAG por temas: artículos y salidas de esbirros, con chat propio",
          "creada", "fuentes", "respuestas con fuentes",
          ("google",), "Cuadernos creados pero vacíos",
          "Llenar «Agentes e IA» y «Librerías Python»"),
    # --- Modelos / esbirros ----------------------------------------------
    Pieza("nvidia", "NVIDIA NIM", "modelos",
          "Modelos grandes por API; GLM 5.3 Flash ya respondió",
          "funciona", "prompt", "texto",
          (), "", "Listar modelos en vivo antes de fijar un ID"),
    Pieza("gemini", "Gemini API (AI Studio)", "modelos",
          "Esbirro API gratuito de Google",
          "pendiente_clave", "prompt", "texto",
          ("google",), "Clave creada; la guardada es inválida; portapapeles",
          "Copiar desde el móvil de Alisa a la tarjeta segura y probar"),
    Pieza("groq", "Groq", "modelos",
          "Inferencia rapidísima gratis: esbirro de reserva",
          "pendiente_clave", "prompt", "texto",
          ("google",), "Claves creadas; falta copiar a la tarjeta segura",
          "Copiar «numero5-taller» y verificar con una llamada"),
    Pieza("openrouter", "OpenRouter", "modelos",
          "Un solo API para muchos modelos: esbirro de reserva",
          "pendiente_clave", "prompt", "texto",
          ("google",), "Clave creada; mismo problema de portapapeles",
          "Copiar «numero5-taller» y verificar con una llamada"),
    Pieza("esbirros_web", "Esbirros web (ChatGPT/Claude/Kimi/Perplexity)",
          "modelos", "Clientes gratuitos a los que encargar cosas",
          "creada", "encargo pequeño", "respuesta sin verificar",
          ("google",)),
    # --- Creación y publicación ------------------------------------------
    Pieza("canva", "Canva", "creacion",
          "Diseño rápido para redes y guías",
          "creada", "idea", "imagen/diseño",
          ("google",)),
    Pieza("comfyui", "ComfyUI (CPU)", "creacion",
          "Generación de imagen local, lenta sin GPU",
          "creada", "prompt/flujo", "imagen",
          (), "Arranca; falta primera generación pequeña",
          "Primera generación pequeña y salida a Drive"),
    Pieza("xtts", "XTTS (coqui-tts)", "creacion",
          "Voz local; pesos y primera prueba pendientes (licencia no comercial)",
          "creada", "texto + referencia con permiso", "audio",
          (), "Pesos sin descargar",
          "Descargar pesos y probar con voz de ejemplo"),
    Pieza("redes", "Redes propias (FB/IG/YouTube)", "publicacion",
          "Actividad genuina en público; también ayuda a Wibo",
          "funciona", "contenido propio", "publicación",
          ("google",)),
    # --- La vértebra ------------------------------------------------------
    Pieza("fastapi", "FastAPI local del taller (:8765)", "vertebra",
          "OpenAPI con las acciones recurrentes: salud, Ollama, mapa",
          "funciona", "petición HTTP local", "JSON",
          ("ollama",)),
    Pieza("puente", "Puente Python de esbirros", "vertebra",
          "Una sola puerta para hablar con cada esbirro y enrutar",
          "funciona", "tarea + destino", "respuesta del esbirro",
          ("ollama", "nvidia"), "", "Ampliar a Gemini/Groq/OpenRouter al guardar claves"),
)

POR_ID = {p.id: p for p in PIEZAS}


@dataclass(frozen=True)
class Flujo:
    """Una sinergia: piezas combinadas para un mismo proyecto."""

    id: str
    nombre: str
    pasos: tuple[str, ...]  # ids de piezas, en orden
    para_que: str
    ejemplo: str


FLUJOS: tuple[Flujo, ...] = (
    Flujo(
        "app_web", "App web con datos en vivo",
        ("gitlab", "render", "firebase", "cloudflare"),
        "GitLab guarda y prueba el código, Render levanta la app "
        "(FastAPI), Firebase da auth y datos en tiempo real, y "
        "Cloudflare sirve el frontal en el borde.",
        "Un panel del taller: estado de piezas en vivo, sin servidor propio.",
    ),
    Flujo(
        "modelo", "Entrenar en la nube, servir ligero",
        ("colab", "drive", "github", "render", "supabase"),
        "Colab/Kaggle ponen la GPU, Drive guarda el artefacto, "
        "GitHub/GitLab versiona el código, Render/Cloudflare sirve la "
        "inferencia ligera y Supabase/Firebase guarda resultados.",
        "Clasificador pequeño de notas: entrena en Colab, responde en Render.",
    ),
    Flujo(
        "esbirros", "Cadena de esbirros con memoria",
        ("ollama", "nvidia", "notebooklm", "vectores", "puente"),
        "Ollama hace el borrador local, un esbirro grande revisa, "
        "NotebookLM aporta fuentes por tema y los vectores recuerdan "
        "lo aprendido; el puente Python enruta cada encargo.",
        "Guía por rama para los demás aprendices, con fuentes y memoria.",
    ),
    Flujo(
        "contenido", "Contenido de principio a fin",
        ("colab", "canva", "comfyui", "redes", "drive"),
        "Estudiar un vídeo/artículo, resumirlo con esbirros, diseñar "
        "en Canva o generar en ComfyUI (GPU de Colab si pesa), "
        "publicar en redes propias y archivar en Drive.",
        "Repost de Atlas ya hecho a mano; este flujo lo vuelve rutina.",
    ),
    Flujo(
        "respaldo", "Respaldo y redespliegue",
        ("github", "gitlab", "drive", "render", "cloudflare"),
        "Si resetean la VM, el taller renace: código en GitHub/GitLab, "
        "copia en Drive y despliegue en Render/Cloudflare.",
        "Repo privado del taller + script que lo levanta otra vez.",
    ),
    Flujo(
        "datos", "Datos relacionales sin servidor",
        ("supabase", "apps_script", "firebase"),
        "Supabase para SQL serio, Firebase para tiempo real y "
        "Apps Script para automatizar lo que vive en Google.",
        "Inventario vivo: Sheets entra por Apps Script, Supabase consulta.",
    ),
)

PLANES: dict[str, tuple[str, ...]] = {
    "app": (
        "1. Código en GitLab (o GitHub) con un pipeline mínimo que pruebe.",
        "2. FastAPI en Render desde ese repo (aceptar que duerme en gratis).",
        "3. Firebase Spark para auth + Firestore; nada de facturación.",
        "4. Frontal en Cloudflare Pages cuando el correo esté verificado.",
        "5. Salidas y copias a Drive; estado en el inventario.",
    ),
    "modelo": (
        "1. Datos y cuaderno en Colab (Kaggle de reserva).",
        "2. Artefacto guardado en Drive, código versionado en GitHub/GitLab.",
        "3. Inferencia ligera en Render/Workers o local con Ollama.",
        "4. Resultados en Supabase/Firebase; lecciones a vectores.",
    ),
    "esbirros": (
        "1. Encargo pequeño y con contexto mínimo, nunca datos privados.",
        "2. Borrador local (Ollama) y revisión de un esbirro grande.",
        "3. Fuentes a NotebookLM por tema; lo útil, a vectores.",
        "4. Resultado como guía por rama para la colonia.",
    ),
    "contenido": (
        "1. Fuente estudiada (vídeo/artículo) y resumen propio.",
        "2. Diseño en Canva o imagen en ComfyUI; voz XTTS solo con permiso.",
        "3. Publicar en redes propias, sin imagen exacta de Johnny Cinco.",
        "4. Archivar en Drive y registrar la publicación.",
    ),
}


def validar() -> list[str]:
    """Comprobaciones de cordura del mapa; lista vacía = todo cuadra."""
    errores: list[str] = []
    if len(POR_ID) != len(PIEZAS):
        errores.append("ids de pieza duplicados")
    for pieza in PIEZAS:
        for dep in pieza.depende_de:
            if dep not in POR_ID:
                errores.append(f"{pieza.id} depende de {dep}, que no existe")
        if pieza.estado == "funciona" and pieza.bloqueo:
            errores.append(f"{pieza.id} dice «funciona» pero tiene bloqueo")
    for flujo in FLUJOS:
        for paso in flujo.pasos:
            if paso not in POR_ID:
                errores.append(f"flujo {flujo.id} usa {paso}, que no existe")
    return errores


def por_capa() -> dict[str, list[Pieza]]:
    capas: dict[str, list[Pieza]] = {}
    for pieza in PIEZAS:
        capas.setdefault(pieza.capa, []).append(pieza)
    return capas


def bloqueadas() -> list[Pieza]:
    return [p for p in PIEZAS if p.bloqueo or p.estado.startswith("pendiente")]


def listas() -> list[Pieza]:
    return [p for p in PIEZAS if p.estado == "funciona"]


def resumen() -> dict:
    return {
        "piezas": len(PIEZAS),
        "funcionando": [p.id for p in listas()],
        "bloqueadas": [
            {"id": p.id, "estado": p.estado, "bloqueo": p.bloqueo,
             "siguiente_paso": p.siguiente_paso}
            for p in bloqueadas()
        ],
        "flujos": [f.id for f in FLUJOS],
        "errores": validar(),
    }


def imprimir_mapa() -> None:
    print("Ordenador en la nube por piezas — vértebra Python de Numero5\n")
    for capa, piezas in por_capa().items():
        print(f"[{capa}]")
        for p in piezas:
            print(f"  {p.nombre:<46} {p.estado:<20} {p.rol}")
        print()
    print(f"Funcionando ya: {len(listas())}/{len(PIEZAS)} piezas.")


def imprimir_bloqueos() -> None:
    for p in bloqueadas():
        print(f"- {p.nombre} ({p.estado}): {p.bloqueo or 'pendiente'}")
        if p.siguiente_paso:
            print(f"    siguiente: {p.siguiente_paso}")


def imprimir_flujos() -> None:
    for f in FLUJOS:
        cadena = " → ".join(POR_ID[i].nombre.split(" (")[0] for i in f.pasos)
        print(f"{f.nombre}\n  {cadena}\n  {f.para_que}\n  Ejemplo: {f.ejemplo}\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("comando", nargs="?", default="mapa",
                        choices=["mapa", "bloqueos", "flujos", "plan", "json"])
    parser.add_argument("tipo", nargs="?", default="app", choices=list(PLANES))
    args = parser.parse_args()
    if args.comando == "mapa":
        imprimir_mapa()
    elif args.comando == "bloqueos":
        imprimir_bloqueos()
    elif args.comando == "flujos":
        imprimir_flujos()
    elif args.comando == "plan":
        print("\n".join(PLANES[args.tipo]))
    else:
        print(json.dumps(
            {"piezas": [asdict(p) for p in PIEZAS],
             "flujos": [asdict(f) for f in FLUJOS],
             "resumen": resumen()},
            ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
