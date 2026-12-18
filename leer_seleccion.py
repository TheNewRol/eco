"""Lee en voz alta el texto seleccionado en cualquier app de Windows, en local, con Piper.

Uso:  python leer_seleccion.py
Atajo: Alt+S -> lee la selección (si ya está leyendo, para).
Salir: Alt+Q
"""
import io
import os
import queue
import re
import signal
import sys
import time
import wave
import tempfile
import threading
import winsound
from pathlib import Path

import keyboard
import numpy as np
import pyperclip

try:
    from piper_tts import PiperVoice, SynthesisConfig
except ImportError:  # piper-tts antiguo
    from piper import PiperVoice, SynthesisConfig

try:
    from langdetect import DetectorFactory, detect_langs

    DetectorFactory.seed = 0  # resultado reproducible
except ImportError:  # sin langdetect, todo se lee con la voz por defecto
    detect_langs = None

HOTKEY = "alt+s"
QUIT_KEY = "alt+q"
DEFAULT_LANG = "es"
LANG_MIN_PROB = 0.9  # confianza mínima para cambiar del idioma por defecto
VOICES_DIR = Path(__file__).parent / "voces"
# idioma -> voz de Piper (descargar con: python -m piper.download_voices <voz> --data-dir voces)
VOICES = {
    "es": "es_MX-claude-high",
    "en": "en_US-lessac-high",
    "ca": "ca_ES-upc_ona-medium",
    "pt": "pt_PT-tugão-medium",
}

# Variación de la voz (por defecto de Piper: 0.667 y 0.8). Más bajo = más estable y menos siseo.
# Pon None en ambos para volver al comportamiento original.
NOISE_SCALE = 0.5
NOISE_W = 0.5

_copy_until = 0.0
_loaded = {}
_stop = threading.Event()
_busy = threading.Lock()


def voice_for(text):
    lang = DEFAULT_LANG
    if detect_langs:
        try:
            best = detect_langs(text)[0]
            # textos cortos o con tecnicismos: solo se cambia de idioma si está bastante claro
            if best.lang == DEFAULT_LANG or best.prob >= LANG_MIN_PROB:
                lang = best.lang
        except Exception:
            pass
    name = VOICES.get(lang, VOICES[DEFAULT_LANG])
    if not (VOICES_DIR / f"{name}.onnx.json").exists():
        print(f"falta la voz {name} (idioma {lang}); uso {VOICES[DEFAULT_LANG]}")
        name = VOICES[DEFAULT_LANG]
    return _load(name)


def _load(name):
    if name not in _loaded:
        _loaded[name] = PiperVoice.load(str(VOICES_DIR / f"{name}.onnx"))
    return _loaded[name], SynthesisConfig(noise_scale=NOISE_SCALE, noise_w_scale=NOISE_W)


def chunks(text, max_len=400):
    """Trocea por frases para empezar a hablar pronto y poder parar."""
    parts, cur = [], ""
    for s in re.split(r"(?<=[.!?\n])\s+", text):
        if len(cur) + len(s) > max_len and cur:
            parts.append(cur)
            cur = ""
        cur += s + " "
    if cur.strip():
        parts.append(cur)
    return parts


# Términos en inglés que la voz española lee mal -> grafía que suena bien. Amplíala a tu gusto.
PRONUNCIATIONS = {
    # h aspirada
    "webhook": "güeb juk", "web hook": "güeb juk", "hook": "juk", "hash": "jach",
    "host": "jost", "localhost": "lócal jost", "hosting": "jóstin",
    "header": "jéder", "handler": "jándler", "hotfix": "jot fix", "handshake": "jand chéic",
    "headless": "jédles",
    # git y control de versiones
    "git": "guit", "github": "guit jab", "gitlab": "guit lab", "commit": "comit",
    "branch": "bránch", "merge": "merch", "pull request": "pul riquést", "pull": "pul",
    "push": "puch", "stash": "estach", "rebase": "ribéis", "cherry-pick": "cheri pic",
    "worktree": "guérk tri", "rollback": "rol bak", "release": "rilís",
    "deploy": "deploi", "ajax": "éiyax", "all": "ol", "main": "mein", "respelling": "rispélin", "respalling": "rispélin", "journal": "yérnal", "queries": "cuíeris", "gallery": "gálleri", "galleries": "gálleris", "stage": "estéich", "staging": "estéidyin", "build": "bild", "backup": "bak ap",
    # desarrollo
    "bug": "bag", "debug": "dibag", "cache": "cach", "callback": "col bak",
    "fallback": "fol bak", "endpoint": "end póint", "middleware": "midelguér",
    "framework": "fréimguerk", "frontend": "frónt end", "backend": "bak end",
    "backoffice": "bak ófis", "fullstack": "ful stak", "stack": "estak",
    "thread": "zred", "async": "eisinc", "await": "eguéit", "array": "arrei",
    "string": "estrin", "bool": "bul", "boolean": "bulián", "query": "cuíeri",
    "script": "escrípt", "parser": "pársser", "refactor": "rifáctor",
    "payload": "péilod", "deprecated": "déprequeited", "typecheck": "taip chec",
    "cleanup": "clin ap", "teardown": "tier daun", "seed": "sid", "loop": "lup",
    "timeout": "taimáut", "flaky": "fléiqui", "legacy": "légasi", "mock": "moc",
    "mockup": "moc ap", "docblock": "doc block", "typeerror": "taip érror",
    "foreach": "for ich", "undefined": "andifáind", "throttle": "zrótl",
    "benchmark": "bench márc", "logging": "loguin", "login": "loguín", "logout": "logáut",
    "lock": "loc", "bucket": "báket", "snapshot": "snapchot", "refresh": "rifrech",
    "wip": "güip",
    # producto y trabajo
    "workflow": "guérk flou", "workspace": "guérk spéis", "feedback": "fid bak",
    "dashboard": "dachbórd", "widget": "güídyet", "plugin": "plágin", "checkout": "chec áut",
    "checklist": "chec list", "check": "chec", "checkbox": "chec box", "tooltip": "tul tip",
    "layout": "léiaut", "viewport": "viuport", "breadcrumb": "bredcram",
    "thumbnail": "zámneil", "screenshot": "escrin chot", "wizard": "güísard",
    "email": "ímeil", "mail": "meil", "password": "pasguord", "token": "tóuken",
    "cookie": "cuqui", "feed": "fid", "skill": "escíl", "tool": "tul",
    "subagent": "sub éiyent", "backlog": "bak log", "tooling": "tuling",
    "readme": "ridmi", "markdown": "márcdaun", "bootstrap": "butstrap", "linter": "línter",
    # lenguajes, herramientas y librerías
    "javascript": "yavascrípt", "typescript": "taipscrípt", "java": "yava",
    "jquery": "yei cuíeri", "python": "páiton", "node": "noud", "react": "riákt",
    "docker": "dóker", "linux": "línuks", "shell": "chel", "powershell": "páuer chel",
    "bash": "bach", "playwright": "pléiguirait", "tailwind": "téilguind",
    "cloudflare": "cláudflér", "firewall": "fáierguol", "wordpress": "guórdpres",
    "woocommerce": "gu cómers", "wpml": "uve doble pe eme ele", "wordfence": "guérdfens",
    "wpdb": "uve doble pe de be", "gutenberg": "gútenberg", "oauth": "o auz",
    "websocket": "güeb soket", "igbinary": "ig báinari", "yaml": "yámel", "json": "yéison",
    "npm": "ene pe eme",
    # siglas
    "api": "a pe i", "url": "u erre ele", "html": "hache te eme ele",
    "css": "ce ese ese", "sql": "ese cu ele", "php": "pe hache pe",
    "http": "hache te te pe", "https": "hache te te pe ese", "cli": "ce ele i",
    "sdk": "ese de ca", "ssh": "ese ese hache", "ftp": "efe te pe",
    "dns": "de ene ese", "csv": "ce ese uve", "xml": "equis eme ele",
    "pdf": "pe de efe", "png": "pe ene ge", "dwg": "de uve doble ge",
    "ui": "iu ai", "ux": "iu equis", "sku": "ese ca u", "www": "uve doble uve doble uve doble",
    "cwd": "ce uve doble de",
}
# más largas primero (que "pull request" gane a "pull") y plural opcional ("hooks", "APIs")
_PRON_RE = re.compile(
    r"\b(" + "|".join(sorted(map(re.escape, PRONUNCIATIONS), key=len, reverse=True)) + r")(s?)\b",
    re.I,
)


def _respell(m):
    out = PRONUNCIATIONS[m.group(1).lower()]
    if m.group(2):
        out += "es" if out.endswith(("sh", "ch", "x", "s")) else "s"
    return out


def clean(text):
    """Quita marcas de markdown que suenan mal al leerlas."""
    text = re.sub(r"```.*?```", " bloque de código. ", text, flags=re.S)
    text = re.sub(r"[`*_#>|]+", "", text)
    text = re.sub(r"https?://\S+", "enlace", text)
    return text.strip()


def respell(text):
    """Cambia los tecnicismos en inglés por una grafía española (solo para voces españolas)."""
    return _PRON_RE.sub(_respell, text)


def get_selection():
    old = pyperclip.paste()
    pyperclip.copy("")
    t0 = time.time()
    while time.time() - t0 < 2 and any(
        keyboard.is_pressed(k) for k in ("alt", "alt gr", "ctrl", "shift", "s")
    ):
        time.sleep(0.02)
    global _copy_until
    _copy_until = time.time() + 1.5
    keyboard.send("ctrl+c")
    text = ""
    for _ in range(20):  # hasta 1 s esperando la copia
        time.sleep(0.05)
        text = pyperclip.paste()
        if text:
            break
    pyperclip.copy(old)
    return text


def play(path):
    with wave.open(path) as w:
        secs = w.getnframes() / w.getframerate()
    winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC)
    end = time.time() + secs
    while time.time() < end and not _stop.is_set():
        time.sleep(0.05)
    if _stop.is_set():
        winsound.PlaySound(None, winsound.SND_PURGE)


# espeak-ng marca con acento tónico casi todas las palabras del español, también las átonas
# ("cada ˈuna ˈes ˈun"), y la voz las lee una a una con pausas ("cada, una"). Se lo quitamos.
_UNSTRESSED_ES = (
    "el la los las un una unos unas de del al a en y e o u ni que se su sus mi mis tu tus "
    "con por para sin es son lo le les me te nos"
).split()
_STRESS = "ˈˌ"
_func_cache = {}


def _no_stress(p):
    return "".join(c for c in p if c not in _STRESS)


def _unstressed_set(voice):
    if id(voice) not in _func_cache:
        _func_cache[id(voice)] = {_no_stress("".join(voice.phonemize(w)[0])) for w in _UNSTRESSED_ES}
    return _func_cache[id(voice)]


def synth_to_wav(voice, cfg, text, w):
    """Como voice.synthesize_wav, pero en voces españolas quita el acento a las palabras átonas."""
    if not voice.config.espeak_voice.startswith("es"):
        return voice.synthesize_wav(text, w, syn_config=cfg)
    func = _unstressed_set(voice)
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(voice.config.sample_rate)
    for sent in voice.phonemize(text):
        words = "".join(sent).split(" ")
        words = [_no_stress(x) if _no_stress(x.rstrip(".,;:!?")) in func else x for x in words]
        # la coma inicial evita que la voz se coma el arranque de la frase ("Hago" sonaba "co")
        phonemes = list(", " + " ".join(words))
        audio = np.asarray(voice.phoneme_ids_to_audio(voice.phonemes_to_ids(phonemes), cfg)).ravel()
        peak = np.abs(audio).max()  # igual que Piper: cada frase se normaliza
        if peak > 1e-8:
            audio = audio / peak
            # se recorta el silencio que deja esa coma: solo interesa su efecto en el modelo
            h = voice.config.sample_rate // 100  # envolvente en ventanas de 10 ms
            env = np.abs(audio[: len(audio) // h * h]).reshape(-1, h).mean(axis=1)
            loud = env > 0.1 * env.max()  # inicio = primeros 30 ms seguidos con voz (ignora clics y soplidos)
            start = int(np.argmax(loud[:-2] & loud[1:-1] & loud[2:])) * h if len(loud) > 2 else 0
            audio = audio[max(0, start - 5 * h):]
        w.writeframes((np.clip(audio, -1, 1) * 32767).astype(np.int16).tobytes())


LEAD_SILENCE = 0.25  # s al inicio de cada lectura: Windows tarda en abrir el audio y se come el principio


def _add_lead_silence(path, secs=LEAD_SILENCE):
    with wave.open(path) as w:
        params, frames = w.getparams(), w.readframes(w.getnframes())
    pad = b"\x00" * (int(secs * params.framerate) * params.nchannels * params.sampwidth)
    with wave.open(path, "wb") as w:
        w.setparams(params)
        w.writeframes(pad + frames)


def _synth_worker(voice, cfg, parts, q):
    """Sintetiza los trozos por adelantado mientras suena el anterior (evita pausas entre ellos)."""
    try:
        for i, part in enumerate(parts):
            if _stop.is_set():
                break
            fd, path = tempfile.mkstemp(suffix=".wav")
            os.close(fd)
            with wave.open(path, "wb") as w:
                synth_to_wav(voice, cfg, part, w)
            if i == 0:
                _add_lead_silence(path)
            q.put(path)
    finally:
        q.put(None)


def speak(text):
    with _busy:
        _stop.clear()
        voice, cfg = voice_for(text)  # el idioma se detecta sobre el texto original
        if voice.config.espeak_voice.startswith("es"):
            text = respell(text)
        q = queue.Queue(maxsize=2)
        threading.Thread(
            target=_synth_worker, args=(voice, cfg, chunks(text), q), daemon=True
        ).start()
        while (path := q.get()) is not None:
            try:
                if not _stop.is_set():
                    play(path)
            finally:
                os.remove(path)


def on_hotkey():
    print("atajo detectado")
    if _busy.locked():
        _stop.set()
        return
    raw = get_selection()
    print("seleccion:", repr(raw[:80]))
    text = clean(raw)
    if text:
        threading.Thread(target=speak, args=(text,), daemon=True).start()

if __name__ == "__main__":
    if sys.platform != "win32":
        sys.exit("Este script es para Windows (usa winsound).")
    # el Ctrl+C simulado llega también a esta consola si tiene el foco: se ignora solo durante la copia
    def _sigint(*_):
        if time.time() > _copy_until:
            raise KeyboardInterrupt
    signal.signal(signal.SIGINT, _sigint)
    # precarga la voz por defecto y hace una síntesis corta para calentar onnxruntime
    print("Cargando voz...")
    voice, cfg = _load(VOICES[DEFAULT_LANG])
    with wave.open(io.BytesIO(), "wb") as w:
        synth_to_wav(voice, cfg, "Listo.", w)
    keyboard.add_hotkey(HOTKEY, on_hotkey)
    print(f"Listo. {HOTKEY} lee la selección (otra vez para parar). {QUIT_KEY} sale.")
    keyboard.wait(QUIT_KEY)
