"""Text normalization helpers."""

import unicodedata


def normalize_label(label: str) -> str:
    """Normalize a label for duplicate detection (NFKC, casefold, collapsed spaces)."""
    return " ".join(unicodedata.normalize("NFKC", label).casefold().split())
