---
type: nota
description: El atajo se detecta pero la selección copiada llega vacía.
aliases: []
updated: 2026-12-17
---

## Observado
2026-12-15, dos pulsaciones: `atajo detectado` y `seleccion: ''`. No se anotó en qué aplicación. El proceso terminó después con código 4, sin causa conocida.

## Hipótesis sin comprobar
- No había texto seleccionado.
- La app enfocada corre como administrador y no recibe el Ctrl+C simulado.
- Las teclas seguían pulsadas al enviar Ctrl+C.

## Tareas
- [x] No se reproduce: el 2026-12-28 la selección llegó completa
