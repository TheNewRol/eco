---
type: nota
description: clean() respela términos ingleses antes de elegir la voz, también para texto en inglés.
aliases: []
updated: 2026-12-18
---

## Observado
Revisando el código: `on_hotkey` llama a `clean` antes de que `voice_for` detecte el idioma. Con texto en inglés, la voz inglesa recibe grafías españolas y la detección trabaja sobre el texto ya modificado.

## Tareas
- [x] Detectar el idioma primero y aplicar `PRONUNCIATIONS` solo con voz española — resuelto en el PR 1
