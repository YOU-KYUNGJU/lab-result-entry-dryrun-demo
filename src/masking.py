from __future__ import annotations

def mask_identifier(value: str, keep_start: int = 2, keep_end: int = 2) -> str:
    text = (value or "").strip()
    if not text:
        return ""
    if len(text) <= keep_start + keep_end:
        return "*" * len(text)
    masked_len = len(text) - keep_start - keep_end
    return text[:keep_start] + ("*" * masked_len) + text[-keep_end:]
