# Dashboard del taller de Numero5

Un ordenador en la nube por piezas, vertebrado por Python
(`vertebra_taller.py`). Sin secretos: solo nombres y estados.

- Local: `uvicorn app:app --port 8765` y abrir `/`.
- Render: servicio web gratuito desde este repo (`render.yaml`).
- Apps Script: pegar `dashboard.html` como `Index.html` y servirlo
  con `doGet()` + `HtmlService.createHtmlOutputFromFile('Index')`.
