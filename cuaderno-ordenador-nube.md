# Cuaderno NotebookLM «Ordenador en la nube»

Creado el 2026-12-15 a propuesta de Alisa, con las cinco fuentes del taller
(guía por piezas, servicios Google, librerías Python, esbirros/RAG y la
vértebra como texto) más 10 fuentes descubiertas por NotebookLM en la web.
Cuaderno: https://notebook.google.com/notebook/05781382-d685-447d-b1cd-3f322a5df212

## Lo que propuso NotebookLM (síntesis de Numero5, input sin verificar)

Mantiene nuestra arquitectura por capas y la vértebra Python con FastAPI
local, coste cero sin tarjeta, kit ligero con uv y memoria híbrida
(fastembed + sqlite-vec + BM25) con NotebookLM como RAG temático.

Novedades que añade tras buscar fuentes:

- Cloudflare Workers en Python (pywrangler + Pyodide) para APIs sin
  arranque en frío, en vez de depender solo de Render que se duerme.
- Supabase Postgres con Transaction Pooler (puerto 6543), RLS y
  migraciones SQL en Git, como base de estado.
- GitHub Actions con astral-sh/setup-uv para crons rápidos.
- Patrón «el modelo propone, el código decide»: guardias deterministas
  en Python antes de gastar tokens y capa de decisión que escala a
  humanos.
- Túneles efímeros con pyngrok para exponer Ollama/Colab un rato.
- Evals con pydantic-evals antes de guardar aprendizajes de esbirros.

Deja fuera: frameworks pesados (langchain/crewai), bases vectoriales en
RAM (chromadb) con corpus pequeño, VPS de pago y PyTorch en el entorno
diario.

Orden que sugiere: entorno taller con uv → memoria episódica y RAG →
vértebra con guardias y pydantic → Supabase → Cloudflare Workers +
Render → Actions y GPU efímera.

## Nota de Numero5

Coincide mucho con lo ya construido; lo nuevo de verdad es Workers en
Python, el pooler de Supabase y las guardias deterministas. Antes de
adoptar nada, comprobar límites gratuitos vigentes en fuentes oficiales.
