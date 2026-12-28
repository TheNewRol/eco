"""Lee en voz alta el texto seleccionado en cualquier app de Windows, en local, con Kokoro.

Uso:  python leer_seleccion.py
Atajo: Alt+S -> lee la selección (si ya está leyendo, para).
Salir: Alt+Q
"""
import queue
import re
import signal
import sys
import time
import textwrap
import threading
from pathlib import Path

import keyboard
import numpy as np
import pyperclip
import sounddevice as sd
from kokoro_onnx import Kokoro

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
KOKORO_MODEL = VOICES_DIR / "kokoro-v1.0.onnx"  # descargar: ver docs de kokoro-onnx
KOKORO_VOICES = VOICES_DIR / "voices-v1.0.bin"
SPEED = 0.9  # 1.0 = normal; más bajo = más lento y pausado
SENTENCE_PAUSE = 0.25  # s entre frases
CLAUSE_PAUSE = 0.1  # s entre cláusulas (comas, punto y coma)
# idioma -> (código de idioma de Kokoro, voz). Voces en español: ef_dora (F), em_alex (M), em_santa (M).
VOICES = {
    "es": ("es", "ef_dora"),
    "en": ("en-us", "af_heart"),
    "pt": ("pt-br", "pf_dora"),
}

LEAD_SILENCE = 0.25  # s al inicio de cada lectura: Windows tarda en abrir el audio y se come el principio

_loaded = None
_stop = threading.Event()
_busy = threading.Lock()
_copy_until = 0.0
_pressed = 0.0  # cuándo se pulsó el atajo


def _lap(step):
    print(f"  {step}: {time.time() - _pressed:.1f} s")


def model():
    global _loaded
    if _loaded is None:
        _loaded = Kokoro(str(KOKORO_MODEL), str(KOKORO_VOICES))
    return _loaded


def voice_for(text):
    """Devuelve (idioma de Kokoro, voz) según el idioma detectado del texto."""
    lang = DEFAULT_LANG
    if detect_langs:
        try:
            best = detect_langs(text)[0]
            # textos cortos o con tecnicismos: solo se cambia de idioma si está bastante claro
            if best.lang == DEFAULT_LANG or best.prob >= LANG_MIN_PROB:
                lang = best.lang
        except Exception:
            pass
    return VOICES.get(lang, VOICES[DEFAULT_LANG])


def chunks(text, sizes=(200, 400), long_sentence=200):
    """Trocea por frases: la primera va sola para empezar pronto y el resto se agrupa."""
    parts, cur = [], ""
    for sentence in re.split(r"(?<=[.!?\n])\s+", text):
        # una frase solo se parte si es muy larga, y por sus comas
        limit = long_sentence if parts else 100  # la primera frase manda en la espera
        units = re.split(r"(?<=[,;:])\s+", sentence) if len(sentence) > limit else [sentence]
        for unit in units:
            for bit in textwrap.wrap(unit, sizes[-1], break_long_words=False):
                if cur and len(cur) + len(bit) > sizes[1 if len(parts) > 1 else 0]:
                    parts.append(cur)
                    cur = ""
                cur += bit + " "
                if not parts and len(cur) >= 20:
                    parts.append(cur)
                    cur = ""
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
    """Cambia los tecnicismos en inglés por una grafía española (solo para voz en español)."""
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


def synth(text, lang, voice_name):
    """Sintetiza un trozo con Kokoro: devuelve (audio mono float32, frecuencia)."""
    audio, sr = model().create(
        text, voice=voice_name, speed=SPEED, lang=lang,
        sentence_pause=SENTENCE_PAUSE, clause_pause=CLAUSE_PAUSE,
    )
    audio = np.clip(np.asarray(audio, dtype=np.float32).ravel(), -1, 1)
    # Kokoro recorta el silencio final: se repone la pausa entre un trozo y el siguiente
    pause = SENTENCE_PAUSE if text.rstrip().endswith((".", "!", "?")) else CLAUSE_PAUSE
    return np.concatenate([audio, np.zeros(int(pause * sr), np.float32)]), sr


def _synth_worker(lang, voice_name, parts, q):
    """Sintetiza los trozos por adelantado mientras suena el anterior."""
    try:
        for part in parts:
            if _stop.is_set():
                break
            item = synth(part, lang, voice_name)
            if part is parts[0]:
                _lap("primer trozo generado")
            q.put(item)
    finally:
        q.put(None)


def play(q):
    """Reproduce todos los trozos en un único flujo de audio, sin reabrirlo entre ellos."""
    stream = None
    try:
        while (item := q.get()) is not None:
            audio, sr = item
            if _stop.is_set():
                continue  # se vacía la cola para que el hilo de síntesis termine
            if stream is None:
                stream = sd.OutputStream(samplerate=sr, channels=1, dtype="float32")
                stream.start()
                _lap("suena")
                audio = np.concatenate([np.zeros(int(LEAD_SILENCE * sr), np.float32), audio])
            step = sr // 20  # bloques de 50 ms para poder parar
            for i in range(0, len(audio), step):
                if _stop.is_set():
                    stream.abort()
                    break
                stream.write(audio[i:i + step])
        if stream and not _stop.is_set():
            stream.stop()  # espera a que suene lo que queda
    finally:
        if stream:
            stream.close()


def speak(text):
    with _busy:
        _stop.clear()
        lang, voice_name = voice_for(text)  # el idioma se detecta sobre el texto original
        if lang == "es":
            text = respell(text)
        q = queue.Queue(maxsize=2)
        threading.Thread(
            target=_synth_worker, args=(lang, voice_name, chunks(text), q), daemon=True
        ).start()
        play(q)


def on_hotkey():
    print("atajo detectado")
    if _busy.locked():
        _stop.set()
        return
    global _pressed
    _pressed = time.time()
    raw = get_selection()
    _lap("texto copiado")
    print("seleccion:", repr(raw[:80]))
    text = clean(raw)
    if text:
        threading.Thread(target=speak, args=(text,), daemon=True).start()


if __name__ == "__main__":
    if sys.platform != "win32":
        sys.exit("Este script es para Windows.")
    # el Ctrl+C simulado llega también a esta consola si tiene el foco: se ignora solo durante la copia
    def _sigint(*_):
        if time.time() > _copy_until:
            raise KeyboardInterrupt
    signal.signal(signal.SIGINT, _sigint)
    # precarga el modelo y hace una síntesis corta para calentar onnxruntime
    print("Cargando voz...")
    synth("Listo.", *VOICES[DEFAULT_LANG])
    keyboard.add_hotkey(HOTKEY, on_hotkey)
    print(f"Listo. {HOTKEY} lee la selección (otra vez para parar). {QUIT_KEY} sale.")
    keyboard.wait(QUIT_KEY)
