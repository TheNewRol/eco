# eco

Lee en voz alta el texto seleccionado en cualquier app de Windows, en local, con [Kokoro](https://github.com/thewh1teagle/kokoro-onnx).

## Instalación

Requiere Windows y Python 3.13.

```powershell
python -m venv .venv
```

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

El modelo y las voces no están en el repositorio (unos 350 MB). Descárgalos en `voces/`:

```powershell
New-Item -ItemType Directory -Force voces
```

```powershell
curl.exe -L -o voces\kokoro-v1.0.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
```

```powershell
curl.exe -L -o voces\voices-v1.0.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
```

## Uso

```powershell
.\.venv\Scripts\python.exe leer_seleccion.py
```

- **Alt+S**: lee la selección; si ya está leyendo, para.
- **Alt+Q**: sale.

Lee en español, inglés o portugués según el idioma que detecta. La voz y la velocidad se cambian en `VOICES` y `SPEED`, al principio de `leer_seleccion.py`.

## Licencia

[GPL-3.0](LICENSE).
