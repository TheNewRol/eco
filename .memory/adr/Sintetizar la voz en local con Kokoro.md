---
type: decision
status: aceptada
fecha: 2026-12-28
description: El texto a voz se hace en local con Kokoro, que sustituye a Piper.
aliases: []
sustituye: "[[adr/Sintetizar la voz en local con Piper]]"
sustituida_por:
updated: 2026-12-28
---

## Contexto
Se quería mejorar la voz de Piper. La sustitución se preparó comparando motores con `prueba_voces.py` (Piper, Kokoro y Pocket TTS), que no está versionado.

## Decisión
Sintetizar en local con Kokoro (`kokoro-onnx`) y reproducir con `sounddevice`.

## Alternativas
- Piper: el motor anterior.
- Pocket TTS: incluido en la comparación; no consta por qué se descartó.

## Consecuencias
El texto sigue sin salir del equipo. Modelo y voces ocupan unos 350 MB. Ya no se lee en catalán. Generar la primera frase tarda alrededor de 1 s en CPU, con picos de 2 a 4 s.

## Fuentes
`leer_seleccion.py`
