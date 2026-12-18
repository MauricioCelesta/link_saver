"""Valores de configuración de Link Saver.

AQUÍ se cambian las direcciones web: CONTACT_URL y GITHUB_REPO_URL.
"""
import json
import os
import sys

APP_NAME = "Link Saver"
APP_VERSION = "1.0.0"

# --- Direcciones editables ---------------------------------------------------
CONTACT_URL = "https://mauriciocelesta.com/contacto"
GITHUB_REPO_URL = "https://github.com/MauricioCelesta/link_saver"
# Página de issues, derivada de la dirección del repositorio.
ISSUES_URL = GITHUB_REPO_URL.rstrip("/") + "/issues"

# --- Archivos, junto al programa --------------------------------------------
FROZEN = getattr(sys, "frozen", False)  # True dentro del .exe generado
if FROZEN:
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Carpeta de datos (base de datos y ajustes):
# - Desde el código fuente: junto al programa.
# - Desde el .exe instalado: carpeta del usuario, porque Archivos de programa
#   no permite escribir. Si hay un archivo "portable.txt" junto al .exe, se
#   usa la carpeta del programa (versión portátil).
if FROZEN and not os.path.exists(os.path.join(BASE_DIR, "portable.txt")):
    DATA_DIR = os.path.join(os.environ.get("APPDATA") or BASE_DIR, "Link Saver")
    os.makedirs(DATA_DIR, exist_ok=True)
else:
    DATA_DIR = BASE_DIR

DB_PATH = os.path.join(DATA_DIR, "link_saver.db")
SETTINGS_PATH = os.path.join(DATA_DIR, "settings.json")

# --- Idiomas -----------------------------------------------------------------
SUPPORTED_LANGUAGES = ("es", "en")
DEFAULT_LANGUAGE = "es"

# --- Formato de exportación --------------------------------------------------
EXPORT_FORMAT_NAME = "link-saver"
EXPORT_FORMAT_VERSION = 1


def detect_system_language():
    """Devuelve 'es' o 'en' según el idioma del sistema; español si no se sabe."""
    name = ""
    try:
        import ctypes

        buf = ctypes.create_unicode_buffer(85)
        if ctypes.windll.kernel32.GetUserDefaultLocaleName(buf, 85):
            name = buf.value
    except Exception:
        name = ""
    if not name:
        name = os.environ.get("LANG", "") or os.environ.get("LC_ALL", "")
    code = name.lower().replace("_", "-").split("-")[0]
    if code in SUPPORTED_LANGUAGES:
        return code
    return DEFAULT_LANGUAGE


def load_settings(path=None):
    path = path or SETTINGS_PATH
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def save_settings(settings, path=None):
    path = path or SETTINGS_PATH
    with open(path, "w", encoding="utf-8") as f:
        json.dump(settings, f, ensure_ascii=False, indent=2)


def get_language(path=None):
    """Idioma guardado, o el del sistema si no hay uno guardado válido."""
    saved = load_settings(path).get("language")
    if saved in SUPPORTED_LANGUAGES:
        return saved
    return detect_system_language()


def set_language(code, path=None):
    settings = load_settings(path)
    settings["language"] = code
    save_settings(settings, path)
