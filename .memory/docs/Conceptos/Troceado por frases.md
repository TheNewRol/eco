---
type: concepto
description: La primera frase va sola para empezar pronto; el resto se agrupa.
aliases: [chunks]
updated: 2026-12-28
---

## Resumen
`chunks` manda sola la primera frase (si pasa de 100 caracteres, hasta su primera coma) y agrupa el resto en bloques de 200 y luego 400.

## Por qué
- La espera hasta el primer audio depende del tamaño del primer bloque.
- Cortar a mitad de frase se oye, así que solo se parte por `,`, `;` o `:` en frases largas.

## Detalle
Un tramo de más de 400 caracteres sin signos se corta entre palabras. La parada (Alt+S) se comprueba cada 50 ms durante la reproducción.

## Relacionado
[[docs/Arquitectura]], [[docs/Entidades/sounddevice]]

## Fuentes
`leer_seleccion.py` (`chunks`, `speak`, `play`)
