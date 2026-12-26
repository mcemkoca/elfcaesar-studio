"""Offline Noto fonts and alphabet-to-font configuration."""
from __future__ import annotations

import ctypes
import logging
import os
from pathlib import Path

from studio_ui.runtime import resource_dir

LOG = logging.getLogger(__name__)
_LOADED_FAMILIES: set[str] = set()
_LOAD_ATTEMPTED = False

ANCIENT_ALPHABET_FONT_MAP = {
    "Futhark": {"family": "Noto Sans Runic", "file": "NotoSansRunic-Regular.ttf",
                "sample": "\u16ba\u16b9\u16bf\u16be\u16b1\u16b2"},
    "Futhorc": {"family": "Noto Sans Runic", "file": "NotoSansRunic-Regular.ttf",
                "sample": "\u16ba\u16b9\u16bf\u16c1\u16b1\u16f0"},
    "Göktürk": {"family": "Noto Sans Old Turkic", "file": "NotoSansOldTurkic-Regular.ttf",
                "sample": "\U00010c00\U00010c02\U00010c24"},
    "Macar Rovás": {"family": "Noto Sans Old Hungarian", "file": "NotoSansOldHungarian-Regular.ttf",
                "sample": "\U00010c80\U00010c82\U00010c84"},
    "Etrüsk": {"family": "Noto Sans Old Italic", "file": "NotoSansOldItalic-Regular.ttf",
                "sample": "\U00010300\U00010301\U00010302"},
    "Fenike": {"family": "Noto Sans Phoenician", "file": "NotoSansPhoenician-Regular.ttf",
                "sample": "\U00010900\U00010901\U00010902"},
    "Ogham": {"family": "Noto Sans Ogham", "file": "NotoSansOgham-Regular.ttf",
                "sample": "\u169b\u1681\u1695\u1683\u169c"},
    "Güney Arap": {"family": "Noto Sans Old South Arabian", "file": "NotoSansOldSouthArabian-Regular.ttf",
                  "sample": "\U00010a60\U00010a61\U00010a62"},
    "Tifinagh": {"family": "Noto Sans Tifinagh", "file": "NotoSansTifinagh-Regular.ttf",
                 "sample": "\u2d30\u2d31\u2d33\u2d49"},
}

FONT_DIR = Path("assets") / "fonts" / "noto"


def font_path(filename: str, base: Path | None = None) -> Path:
    root = base if base is not None else resource_dir()
    return root / FONT_DIR / filename


def load_ancient_fonts(root=None, base: Path | None = None) -> dict[str, str]:
    """Register bundled font files and return loaded family names."""
    global _LOAD_ATTEMPTED
    _LOAD_ATTEMPTED = True
    _LOADED_FAMILIES.clear()
    loaded: dict[str, str] = {}
    family_by_file: dict[str, str] = {}
    for item in ANCIENT_ALPHABET_FONT_MAP.values():
        family_by_file.setdefault(item["file"], item["family"])

    for filename, family in family_by_file.items():
        path = font_path(filename, base)
        if not path.is_file():
            LOG.warning("Bundled ancient alphabet font bulunamadı: %s", path)
            continue
        try:
            if os.name == "nt":
                gdi32 = ctypes.WinDLL("gdi32")
                registered = gdi32.AddFontResourceExW(str(path), 0x10, 0)
                if not registered:
                    raise OSError("Windows font kaydı başarısız")
            elif os.name == "posix":
                registered = False
                try:
                    fontconfig = ctypes.cdll.LoadLibrary("libfontconfig.so.1")
                    fontconfig.FcInit()
                    fontconfig.FcConfigAppFontAddFile.argtypes = [
                        ctypes.c_void_p, ctypes.c_char_p
                    ]
                    fontconfig.FcConfigAppFontAddFile.restype = ctypes.c_bool
                    registered = bool(fontconfig.FcConfigAppFontAddFile(
                        None, os.fsencode(str(path))
                    ))
                except (OSError, AttributeError):
                    pass
                if not registered:
                    raise OSError("Fontconfig font kaydı başarısız")
            else:
                raise OSError("Bu platform için otomatik font kaydı desteklenmiyor")
            _LOADED_FAMILIES.add(family)
            loaded[family] = family
        except Exception as exc:
            LOG.warning("Font yüklenemedi (%s): %s", path.name, exc)
    return loaded


def get_alphabet_font(alphabet_name: str, fallback: str = "TkDefaultFont",
                      base: Path | None = None) -> str:
    """Return the configured Noto family only when its bundled file exists."""
    item = ANCIENT_ALPHABET_FONT_MAP.get(alphabet_name)
    if item is None:
        return fallback
    if not font_path(item["file"], base).is_file():
        LOG.warning("Fallback font kullanılıyor: %s için %s yok", alphabet_name, item["file"])
        return fallback
    if _LOAD_ATTEMPTED and item["family"] not in _LOADED_FAMILIES:
        LOG.warning("Fallback font kullanılıyor: %s yüklenemedi", item["family"])
        return fallback
    return item["family"]
