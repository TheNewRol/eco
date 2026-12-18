---
type: concepto
description: langdetect elige la voz según el idioma del texto; si no hay voz, se usa la española.
aliases: [Deteccion de idioma, idioma]
updated: 2026-12-18
---

## Resumen
`voice_for` usa `detect_langs` con semilla fija. Solo cambia del español si la confianza llega a `LANG_MIN_PROB` (0,9). Si falta el modelo, usa `es_MX-claude-high` y lo avisa por consola.

## Idiomas configurados
es, en, ca y pt. Ver estado de descarga en [[docs/Instalación]].

## Límites
La detección corre sobre el texto original, antes del respelling. Los textos cortos se detectan mal; por eso el umbral.

## Relacionado
[[docs/Entidades/langdetect]], [[docs/Conceptos/Limpieza del texto]]

## Fuentes
`leer_seleccion.py` (`voice_for`, `VOICES`)
