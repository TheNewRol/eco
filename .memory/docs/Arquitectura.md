---
type: referencia
description: Flujo de leer_seleccion.py desde el atajo hasta el audio.
aliases: [flujo]
updated: 2026-12-18
---

## Resumen
Un solo script: atajo global → copia la selección → limpia el texto → detecta idioma → sintetiza por frases → reproduce.

## Flujo
1. `keyboard` registra Alt+S (leer o parar) y Alt+Q (salir).
2. `get_selection` guarda el portapapeles, lo vacía, espera a que se suelten las teclas, envía Ctrl+C y lo restaura.
3. `clean` quita markdown y URLs.
4. `speak` detecta el idioma sobre el texto original (`voice_for`) y, con voz española, aplica [[docs/Pronunciación]].
5. `chunks` trocea en bloques de hasta 400 caracteres para empezar pronto y poder parar.
6. Un hilo sintetiza los bloques por adelantado (cola de 2) mientras `winsound` reproduce el anterior; el primero lleva 0,25 s de silencio inicial.

## Detalles
- El Ctrl+C simulado llega también a la consola: `SIGINT` se ignora durante la copia.
- Se precarga la voz por defecto y se hace una síntesis corta para calentar onnxruntime.

## Relacionado
[[adr/Sintetizar la voz en local con Piper]]

## Fuentes
`leer_seleccion.py`
