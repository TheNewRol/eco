---
type: entidad
description: Piper, motor de texto a voz local que usa modelos ONNX.
aliases: [piper-tts]
tags: [tts, herramienta]
updated: 2026-12-18
---

## Resumen
Paquete `piper-tts` (1.9.1 instalado). Cada voz son dos ficheros en `voces/`: `.onnx` y `.onnx.json`. Se ejecuta con onnxruntime.

## En eco
- `PiperVoice.load` carga la voz y `synthesize_wav` escribe el WAV.
- Se precarga la voz por defecto y se hace una síntesis corta para calentar onnxruntime.
- Se configura con `noise_scale` y `noise_w` (`NOISE_SCALE`, `NOISE_W`, ambos 0,5; `None` devuelve los valores por defecto de Piper). Se eliminó `SPEAKERS`: las voces multilocutor usan el locutor por defecto.
- En voces españolas se sintetiza fonema a fonema (`synth_to_wav`): se quita el acento a las palabras átonas y se recorta el silencio inicial.
- Licencia GPL-3.0.

## Relacionado
[[adr/Sintetizar la voz en local con Piper]], [[adr/No versionar las voces en git]]

## Fuentes
`leer_seleccion.py`, `requirements.txt`
