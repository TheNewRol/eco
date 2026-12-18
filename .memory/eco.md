---
type: proyecto
status: activo
description: Lee en voz alta, en local, el texto seleccionado en cualquier app de Windows.
aliases: [lector de selección]
tags: [python, tts, windows]
inicio: 2026-12-15
repo: https://github.com/TheNewRol/eco
cliente:
updated: 2026-12-18
---

## Resumen
Script de Python que lee con Piper (TTS local) el texto seleccionado al pulsar Alt+S.

## Estado actual
Arranca y carga la voz. En la prueba del 2026-12-15 el atajo se detectó dos veces pero la selección llegó vacía: la lectura de extremo a extremo no está verificada. Siguiente paso: reproducirlo, ver [[backlogs/Selección vacía al pulsar Alt+S]].

## Contexto para la IA
- Windows 10, Python 3.13, entorno en `.venv/`. Dependencias en `requirements.txt`.
- Todo el código está en `leer_seleccion.py`. No hay tests.
- Arranque: `.\.venv\Scripts\python.exe -u leer_seleccion.py`
- Las voces (`voces/`) no se versionan.
- Más detalle en [[docs/docs]] (la wiki), [[docs/Arquitectura]] e [[docs/Instalación]].

## Tareas
Ver [[backlogs/backlogs]].

## Decisiones
- [[adr/Sintetizar la voz en local con Piper]] — aceptada
- [[adr/No versionar las voces en git]] — aceptada
- [[adr/Licenciar con PolyForm Noncommercial]] — sustituida
- [[adr/Licenciar con GPL-3.0]] — aceptada

## Bitácora
### 2026-12-18
Fusionado el PR 1 de Carlos Valle: idioma más estable, síntesis por adelantado y pronunciación solo en voces españolas.
Repo público, historial reescrito con correo noreply y licencia GPL-3.0.
La wiki vive en `docs/`: añadidos conceptos y entidades.
### 2026-12-17
Creada la wiki `.memory/`.
### 2026-12-16
Creado el repositorio privado en GitHub.
### 2026-12-15
Reinstalado Python y recreado `.venv`; el script arranca.

## Relacionado
[[lessons/lessons]]

## Fuentes
`leer_seleccion.py`, `README.md`.
