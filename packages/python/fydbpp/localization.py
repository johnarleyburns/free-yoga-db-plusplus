"""Locale normalization and deterministic fallback helpers.

Fallback order is always ``requested locale -> base language -> en``. Pose and
routine IDs remain the identity key; localized names never replace them.
"""

from __future__ import annotations

import re
import unicodedata


def normalize_locale(locale: str | None) -> str:
    """Normalize ``_`` separators and casing for common BCP-47 tags."""
    raw = (locale or "en").strip().replace("_", "-")
    if not raw:
        return "en"
    parts = raw.split("-")
    normalized = [parts[0].lower()]
    for part in parts[1:]:
        if len(part) == 2:
            normalized.append(part.upper())
        elif len(part) == 4:
            normalized.append(part.title())
        else:
            normalized.append(part)
    return "-".join(normalized)


def locale_candidates(locale: str | None) -> list[str]:
    """Return requested locale, base language, then English without duplicates."""
    requested = normalize_locale(locale)
    parts = requested.split("-")
    base = parts[0]
    candidates = [requested]

    if base == "zh":
        script = next((part for part in parts[1:] if part in {"Hans", "Hant"}), None)
        region = next((part for part in parts[1:] if len(part) == 2), None)
        if script and f"zh-{script}" not in candidates:
            candidates.append(f"zh-{script}")
        elif region in {"CN", "SG", "MY"}:
            candidates.append("zh-Hans")
        elif region in {"TW", "HK", "MO"}:
            candidates.append("zh-Hant")

    if base not in candidates:
        candidates.append(base)
    if "en" not in candidates:
        candidates.append("en")
    return candidates


def searchable(value: str) -> str:
    """Fold case and diacritics for locale-independent lookup."""
    folded = unicodedata.normalize("NFKD", value).casefold()
    folded = "".join(char for char in folded if not unicodedata.combining(char))
    return re.sub(r"\s+", " ", folded).strip()
