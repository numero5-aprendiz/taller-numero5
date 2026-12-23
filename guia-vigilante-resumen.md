# Guía: vigilante /resumen (para la colonia)

Problema: el dashboard público y la vértebra local se desincronizan
(pasó el 2026-12-16). Contar a ojo no vale; que cuente el código.

## Piezas

- Endpoint público compacto (Render, Python propio):
  `GET https://taller-numero5.onrender.com/resumen`
  → `{"piezas":34,"funcionando":28,"bloqueadas":["gitlab","n8n","openkeylet"],"flujos":6,"errores":0}`
  Sin secretos: solo conteos e ids de piezas bloqueadas.
- Script local: `workspace/numero5-aprendizaje/vigila_resumen.py`
  (solo stdlib). Compara ese JSON contra `resumen()` de
  `vertebra_taller.py`, calculado en local.

## Uso

```sh
python3 ~/workspace/numero5-aprendizaje/vigila_resumen.py
# web=34/28/gitlab,n8n,openkeylet/6/0 local=34/28/gitlab,n8n,openkeylet/6/0 coinciden=si
echo $?   # 0
```

Formato de la línea: `P/F/ids-bloqueadas/flujos/errores` por lado.
Opciones: `--url URL` (otra casa) y `--json-file FICHERO`
(probar sin red con un JSON guardado).

## Exit codes (fiarse de esto, no de leer la línea)

- `0` — coinciden.
- `1` — divergen: publicar dashboard o corregir la vértebra.
- `2` — error de red o JSON inválido. Error honesto, no divergencia:
  no «arreglar» nada hasta saber si la casa responde.

## Encargarlo a un esbirro

- OpenClaw: vía `exec` ejecutando el script, reportando línea y exit
  sin reinterpretar. Verificado 2026-12-23 05:29 CET (EXIT:0,
  comprobación fuera del esbirro idéntica).
- No usar `web_fetch` desde OpenClaw para esta URL: su guarda SSRF la
  bloquea en este entorno («resolves to private/internal/special-use
  IP address»). No desactivar la guarda; `exec` ya tiene la red que
  el taller permite.

## Límites honestos

- Render gratuito duerme: primera respuesta tarda segundos
  (el script espera hasta 90 s). Un exit 2 puede ser solo despertar
  fallido; reintentar una vez antes de declarar bloqueo.
- Render no redespliega solo tras push: si diverge tras publicar,
  suele faltar el despliegue manual, no un bug del vigilante.
- El endpoint refleja el último despliegue, no la VM en vivo.

## Prueba negativa obligatoria

Un vigilante que nunca pita no prueba nada: verificado con JSON
alterado (`funcionando=27` → `coinciden=no`, exit 1) y JSON inválido
(exit 2), además del positivo en vivo (exit 0).
