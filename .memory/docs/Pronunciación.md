---
type: referencia
description: Respelling de términos técnicos en inglés para que la voz española los lea bien.
aliases: [Pronunciacion, respelling]
updated: 2026-12-18
---

## Resumen
El diccionario `PRONUNCIATIONS` de `leer_seleccion.py` cambia cada término por una grafía que la voz española lee bien.

## Reglas
- Solo se aplica con voces españolas, después de detectar el idioma (`respell`, separado de `clean`).
- Solo palabras completas, sin distinguir mayúsculas.
- Las entradas largas se prueban antes («pull request» antes que «pull»).
- Acepta el plural en `s`; añade `es` si la grafía acaba en `sh`, `ch`, `x` o `s`.
- Para añadir un término, una entrada `"término": "grafía"` con la clave en minúsculas.

## Relacionado


## Fuentes
`leer_seleccion.py`
