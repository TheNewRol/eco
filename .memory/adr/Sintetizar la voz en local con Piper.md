---
type: decision
status: sustituida
fecha: 2026-12-15
description: El texto a voz se hace en local con Piper.
aliases: []
sustituye:
sustituida_por: "[[adr/Sintetizar la voz en local con Kokoro]]"
updated: 2026-12-28
---

## Contexto
Hay que leer en voz alta texto seleccionado en cualquier app. ADR reconstruido a partir del código; la fecha es la del primer registro, no la de la decisión original.

## Decisión
Sintetizar en local con Piper (`piper-tts`).

## Alternativas
No consta qué se comparó.

## Consecuencias
El texto no sale del equipo y no hay coste por uso. Cada voz es un modelo de 60 a 110 MB. `piper-tts` es GPL-3.0, a tener en cuenta si se publica o distribuye.

## Fuentes
`leer_seleccion.py`
