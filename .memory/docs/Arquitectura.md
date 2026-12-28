---
type: referencia
description: Flujo de leer_seleccion.py desde el atajo hasta el audio.
aliases: [flujo]
updated: 2026-12-28
---

## Resumen
Un solo script: atajo global → copia la selección → limpia el texto → detecta idioma → sintetiza por frases → reproduce.

## Flujo
1. `keyboard` registra Alt+S (leer o parar) y Alt+Q (salir).
2. `get_selection` guarda el portapapeles, lo vacía, espera a que se suelten las teclas, envía Ctrl+C y lo restaura.
3. `clean` quita markdown y URLs.
4. `speak` detecta el idioma sobre el texto original (`voice_for`) y, con voz española, aplica [[docs/Pronunciación]].
5. `chunks` manda sola la primera frase y agrupa el resto: [[docs/Conceptos/Troceado por frases]].
6. Un hilo sintetiza los bloques por adelantado (cola de 2) y `play` los reproduce en un único flujo de `sounddevice`, con 0,25 s de silencio inicial.

## Detalles
- El Ctrl+C simulado llega también a la consola: `SIGINT` se ignora durante la copia.
- La consola muestra los tiempos desde Alt+S.
- Se precarga el modelo y se hace una síntesis corta para calentar onnxruntime.

## Relacionado
[[adr/Sintetizar la voz en local con Kokoro]]

## Fuentes
`leer_seleccion.py`
