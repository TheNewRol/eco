---
type: concepto
description: langdetect elige la voz según el idioma del texto; si no hay voz, se usa la española.
aliases: [Deteccion de idioma, idioma]
updated: 2026-12-28
---

## Resumen
`voice_for` usa `detect_langs` con semilla fija. Solo cambia del español si la confianza llega a `LANG_MIN_PROB` (0,9). Un idioma sin voz configurada se lee con la española.

## Idiomas configurados
es, en y pt.

## Límites
La detección corre sobre el texto original, antes del respelling. Los textos cortos se detectan mal; por eso el umbral.

## Relacionado
[[docs/Entidades/langdetect]], [[docs/Conceptos/Limpieza del texto]]

## Fuentes
`leer_seleccion.py` (`voice_for`, `VOICES`)
