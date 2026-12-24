"""Test bootstrap.

The unit tests exercise pure logic and routing only: every external
service (Groq, Gemini, NewsAPI, OpenWeatherMap, SMTP, YouTube) and all
audio hardware are mocked. So that the suite also runs in CI without
installing the full voice stack, any third-party module that is not
installed is replaced with a minimal stub before the project modules
are imported. ``voice`` is always stubbed because importing the real
module initialises a text-to-speech engine.
"""

import importlib.util
import os
import sys
import types

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _stub(name, **attrs):
    module = types.ModuleType(name)
    for key, value in attrs.items():
        setattr(module, key, value)
    sys.modules[name] = module
    return module


def _missing(name):
    try:
        return importlib.util.find_spec(name) is None
    except (ImportError, ValueError):
        return True


if _missing("requests"):
    exceptions = types.SimpleNamespace(
        ConnectionError=type("ConnectionError", (Exception,), {}),
        Timeout=type("Timeout", (Exception,), {}),
    )
    _stub("requests", get=None, exceptions=exceptions)
if _missing("dotenv"):
    _stub("dotenv", load_dotenv=lambda *a, **k: None)
if _missing("deep_translator"):
    _stub("deep_translator", GoogleTranslator=object)
if _missing("google"):
    google = _stub("google")
    google.genai = _stub("google.genai", Client=object)
if _missing("groq"):
    _stub("groq", Groq=object)
if _missing("yt_dlp"):
    _stub("yt_dlp", YoutubeDL=object)

# Never import the real voice module in tests (it starts a TTS engine).
spoken = []
_stub(
    "voice",
    speak=spoken.append,
    set_voice=lambda name: None,
    listen_for_command=lambda name: "",
    listen_for_wakeWord=lambda: "orion",
)
