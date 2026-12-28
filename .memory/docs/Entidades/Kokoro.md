---
type: entidad
description: Kokoro, motor de texto a voz local que usa un modelo ONNX.
aliases: [kokoro-onnx]
tags: [tts, herramienta]
updated: 2026-12-28
---

## Resumen
Paquete `kokoro-onnx` (0.7.0). Un modelo (`kokoro-v1.0.onnx`) y un fichero de voces (`voices-v1.0.bin`) en `voces/`.

## En eco
- Voces en `VOICES`: `ef_dora` (es), `af_heart` (en), `pf_dora` (pt).
- `SPEED`, `SENTENCE_PAUSE` y `CLAUSE_PAUSE` ajustan el ritmo.
- `synth` devuelve el audio en memoria y repone la pausa final, que Kokoro recorta.
- Se precarga el modelo y se hace una síntesis corta al arrancar.

## Relacionado
[[adr/Sintetizar la voz en local con Kokoro]], [[adr/No versionar las voces en git]]

## Fuentes
`leer_seleccion.py`, `requirements.txt`
