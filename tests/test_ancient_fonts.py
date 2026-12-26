from pathlib import Path

from elfcaesar.ancient_fonts import (
    ANCIENT_ALPHABET_FONT_MAP,
    FONT_DIR,
    font_path,
    get_alphabet_font,
)


EXPECTED = {
    "Futhark": "Noto Sans Runic",
    "Futhorc": "Noto Sans Runic",
    "Göktürk": "Noto Sans Old Turkic",
    "Macar Rovás": "Noto Sans Old Hungarian",
    "Etrüsk": "Noto Sans Old Italic",
    "Fenike": "Noto Sans Phoenician",
    "Ogham": "Noto Sans Ogham",
    "Güney Arap": "Noto Sans Old South Arabian",
    "Tifinagh": "Noto Sans Tifinagh",
}


def test_ancient_alphabet_mapping_covers_supported_names():
    assert set(ANCIENT_ALPHABET_FONT_MAP) == set(EXPECTED)
    for name, family in EXPECTED.items():
        assert ANCIENT_ALPHABET_FONT_MAP[name]["family"] == family
        ANCIENT_ALPHABET_FONT_MAP[name]["sample"].encode("utf-8")


def test_bundled_ancient_font_files_exist():
    root = Path(__file__).resolve().parent.parent
    unique_files = {item["file"] for item in ANCIENT_ALPHABET_FONT_MAP.values()}
    assert len(unique_files) == 8
    for filename in unique_files:
        path = root / FONT_DIR / filename
        assert path.is_file()
        assert path.stat().st_size > 1_000


def test_bundled_font_paths_are_resource_relative():
    root = Path(__file__).resolve().parent.parent
    for item in ANCIENT_ALPHABET_FONT_MAP.values():
        path = font_path(item["file"], root)
        assert path.is_relative_to(root)


def test_missing_font_uses_safe_fallback(tmp_path):
    assert get_alphabet_font("Futhark", fallback="TkDefaultFont", base=tmp_path) == "TkDefaultFont"
    assert get_alphabet_font("Bilinmeyen", fallback="TkDefaultFont", base=tmp_path) == "TkDefaultFont"
