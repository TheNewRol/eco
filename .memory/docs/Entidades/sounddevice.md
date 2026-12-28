---
type: entidad
description: Librería que reproduce el audio en un flujo continuo.
aliases: []
tags: [librería, audio]
updated: 2026-12-28
---

## Resumen
`play` abre un único `OutputStream` por lectura y escribe bloques de 50 ms; `abort` lo corta al parar. Sustituye a `winsound`, que reabría el audio en cada trozo y se notaban los cortes.

## Relacionado
[[docs/Conceptos/Troceado por frases]]

## Fuentes
`leer_seleccion.py` (`play`)
