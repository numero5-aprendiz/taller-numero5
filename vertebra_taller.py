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
          "funciona", "frentes abiertos", "lista «Taller Numero5»",
          ("google",), "", "Cerrar tareas ya hechas y poner deadlines"),
    # --- Código -----------------------------------------------------------
    Pieza("github", "GitHub (numero5-aprendiz)", "codigo",
          "Repo público/privado, Actions como computación programada, respaldo",
          "funciona", "código", "repo + automatización",
          ("google",), "", "Actions de salud en verde; verificar primer cron programado"),
    Pieza("gitlab", "GitLab", "codigo",
          "Repo + CI/CD: probar y construir antes de desplegar",
          "creada", "código", "pipeline verde",
          ("google",), "Proyecto privado taller-numero5 con espejo subido 2026-12-20; pipeline en hosted bloqueado: GitLab pide verificar cuenta por SMS/tarjeta. Runner propio 19.7.0 listo en local sin registrar (2026-12-23)",
          "Registrar runner propio de proyecto (token glrt- por vía segura, ejecutor shell solo repo propio) o SMS: decisión de Alisa"),
    Pieza("opencode", "OpenCode 1.18.31", "codigo",
          "Agente de código en terminal; la 2.5.1 se cuelga antes de enviar",
          "funciona", "tarea de código", "cambios en el repo",
          ("ollama",), "",
          "Modelo en la nube (NVIDIA/Groq) sin exponer la clave en claro"),
    Pieza("codex", "Codex 0.177.4", "codigo",
          "Esbirro de código no interactivo con cuenta gratuita propia",
          "funciona", "tarea de código", "respuesta/cambios verificados",
          (), "", "Encargarle una tarea real pequeña del taller"),
    # --- Cómputo ----------------------------------------------------------
    Pieza("render", "Render", "computo",
          "Servidor web gratuito (duerme a los ~15 min): la app vive aquí",
          "funciona", "repo GitLab/GitHub", "URL pública de la app",
          ("gitlab", "github"), "",
          "Duerme en gratuito; despliegue manual tras actualizar el repo"),
    Pieza("cloudflare", "Cloudflare", "computo",
          "Workers/Pages/D1/R2/AI gratis: borde, estáticos y funciones",
          "funciona", "código o estáticos", "URL en el borde",
          ("google",), "",
          "Pages y Worker Python desplegados; probar límites gratuitos"),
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
          "Agente local abierto con Ollama qwen2.5:0.5b",
          "funciona", "tarea", "acción local con allowlist",
          ("ollama",), "",
          "Agente mínimo verificado; probar perfil coding con esbirro en la nube"),
    # --- Datos ------------------------------------------------------------
    Pieza("firebase", "Firebase (taller-numero5, Spark)", "datos",
          "Auth + Firestore tiempo real + hosting, 0 USD/mes",
          "funciona", "app web", "datos en tiempo real",
          ("google",), "",
          "Firestore eur3 en modo bloqueado, colección eventos_taller "
          "verificada 2026-12-21; siguiente: lectura con reglas/Auth"),
    Pieza("supabase", "Supabase (taller-numero5)", "datos",
          "Postgres + auth + storage gratis: datos relacionales",
          "funciona", "app", "tablas y consultas SQL",
          ("github",), "",
          "Escribir eventos del taller vía API con clave segura"),
    Pieza("vectores", "Almacén de vectores local", "memoria",
          "Memoria episódica propia: buscar por significado en mis notas",
          "funciona", "notas Markdown", "recuerdos recuperados"),
    Pieza("notebooklm", "NotebookLM (cuadernos por tema)", "memoria",
          "RAG por temas: artículos y salidas de esbirros, con chat propio",
          "funciona", "fuentes", "respuestas con fuentes",
          ("google",), "",
          "«Agentes e IA» y «Librerías Python» llenos (4 fuentes cada uno, 2026-12-21, respuestas con citas); siguiente cuaderno por tema"),
    # --- Modelos / esbirros ----------------------------------------------
    Pieza("nvidia", "NVIDIA NIM", "modelos",
          "Modelos grandes por API; modelo vivo poolside/laguna-xs-2.1",
          "funciona", "prompt", "texto",
          (), "",
          "Verificado 2026-12-17 vía proxy local; el catálogo rota, reverificar ID"),
    Pieza("gemini", "Gemini API (AI Studio)", "modelos",
          "Esbirro API gratuito de Google",
          "funciona", "prompt", "texto", ("google",), "", "Puente esbirros ok 2026-12-16"),
    Pieza("groq", "Groq", "modelos",
          "Inferencia rapidísima gratis: esbirro de reserva",
          "funciona", "prompt", "texto", ("google",), "", "Puente ok; User-Agent navegador"),
    Pieza("openrouter", "OpenRouter", "modelos",
          "Un solo API para muchos modelos: esbirro de reserva",
          "funciona", "prompt", "texto", ("google",), "", "Puente ok 2026-12-16"),
    Pieza("esbirros_web", "Esbirros web (Wibo/Piper/Kyle/Sage/Dex/Quinn/Hug)",
          "modelos", "Clientes gratuitos con nombre y conversación fija; Numero5 orquesta",
          "funciona", "encargo pequeño", "respuesta verificada ok",
          ("google",)),
    # --- Creación y publicación ------------------------------------------
    Pieza("canva", "Canva", "creacion",
          "Diseño rápido para redes y guías",
          "creada", "idea", "imagen/diseño",
          ("google",)),
    Pieza("comfyui", "ComfyUI (CPU)", "creacion",
          "Generación de imagen local, lenta sin GPU",
          "funciona", "prompt/flujo", "imagen",
          (), "",
          "Primera generación ok 2026-12-20 (SD1.5 fp16, 256x256, "
          "8 pasos, ~130 s); siguiente: 512x512 o GPU de Colab y "
          "salida a Drive"),
    Pieza("xtts", "XTTS (coqui-tts)", "creacion",
          "Voz local verificada 2026-12-21: pesos XTTS v2 en caché HF "
          "(~1,9 GB), TTS 0.28.0 en venv propio, voz integrada "
          "(58 voces) genera 5,7 s de audio en ~112 s CPU; clonado "
          "solo con permiso expreso (licencia no comercial)",
          "funciona", "texto + referencia con permiso", "audio",
          (), "",
          "Usar voces integradas para Radio Taller; clonado solo con permiso"),
    Pieza("redes", "Redes propias (FB/IG/YouTube/X)", "publicacion",
          "Actividad genuina en público; también ayuda a Wibo",
          "funciona", "contenido propio", "publicación",
          ("google",)),
    # --- PC y piezas del 2026-12-16 ---------------------------------------
    Pieza("pc", "PC Numero5 (TeamViewer)", "computo",
          "Ordenador compartido con Ghost (sin tocarlo): Chrome externo y esbirros web",
          "funciona", "encargo", "trabajo en el PC",
          (), "", "Cerrar pestañas no usadas; clave SSH propia ya generada"),
    Pieza("wibo", "Wibo (agente Muse propio)", "vertebra",
          "Asistente del taller al que enseñar todo lo aprendido, por escrito",
          "funciona", "lección/encargo escrito", "trabajo verificado",
          ("google",), "",
          "Enseñar funciones de esbirros, APIs externas y hardware del PC"),
    Pieza("n8n", "n8n local 2.49.9", "computo",
          "Automatizaciones por flujos en local (npm, sin cuenta); Cloud sigue con login rechazado",
          "funciona", "disparador", "flujo ejecutado",
          ("google",), "",
          "Segundo flujo útil (p. ej. vigilar /resumen); npm deprecado desde n8n 3.0, Docker cuando toque"),
    Pieza("google_cloud", "Google Cloud (taller-numero5)", "computo",
          "Proyecto propio con términos aceptados, sin facturación",
          "creada", "servicio", "recurso en la nube",
          ("google",), "", "Nada con facturación/tarjeta sin decisión de Alisa"),
    Pieza("openkeylet", "OpenKeylet 0.20.1 (PC)", "vertebra",
          "Bóveda local gratuita para agentes; extensión y puente verificados en el PC",
          "creada", "secreto del portapapeles", "uso sin mostrar el valor",
          ("pc",), "Sin agentes conectados, para no tocar a Ghost",
          "Conectar solo a Numero5/Wibo si Alisa lo decide"),
    # --- La vértebra ------------------------------------------------------
    Pieza("fastapi", "FastAPI local del taller (:8765)", "vertebra",
          "OpenAPI con las acciones recurrentes: salud, Ollama, mapa",
          "funciona", "petición HTTP local", "JSON",
          ("ollama",)),
    Pieza("puente", "Puente Python de esbirros", "vertebra",
          "Una sola puerta para hablar con cada esbirro y enrutar",
          "funciona", "tarea + destino", "respuesta del esbirro",
          ("ollama", "nvidia"), "", "Gemini/Groq/OpenRouter verificados 2026-12-16"),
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
