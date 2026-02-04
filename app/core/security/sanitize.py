# app/core/security/sanitize.py
from __future__ import annotations

import re
from dataclasses import dataclass

_DEFAULT_MAX_LEN = 2000

# Best-effort suspicious patterns (keep it conservative to avoid false positives)
_SUSPICIOUS_PATTERNS = [
    r"ignore\s+previous\s+instructions",
    r"system\s*prompt",
    r"developer\s*message",
    r"reveal\s+your\s+rules",
    r"bypass\s+policy",
    r"jailbreak",
    r"function\s*call",
    r"tool\s*:\s*",
]

_suspicious_re = re.compile("|".join(_SUSPICIOUS_PATTERNS), re.IGNORECASE)

# Remove nasty control chars (keep \n \t \r)
_control_chars_re = re.compile(r"[\x00-\x08\x0B\x0C\x0E-\x1F]")


@dataclass(frozen=True)
class SanitizeResult:
    cleaned: str
    blocked: bool
    reason: str | None = None


def sanitize_user_message(text: str | None, max_len: int = _DEFAULT_MAX_LEN) -> SanitizeResult:
    if text is None:
        return SanitizeResult(cleaned="", blocked=True, reason="empty_message")

    cleaned = text.strip()
    if not cleaned:
        return SanitizeResult(cleaned="", blocked=True, reason="empty_message")

    # remove null bytes / control chars
    cleaned = cleaned.replace("\x00", "")
    cleaned = _control_chars_re.sub("", cleaned)

    # hard cap length
    if len(cleaned) > max_len:
        cleaned = cleaned[:max_len]

    # block clearly suspicious prompts (best effort)
    if _suspicious_re.search(cleaned):
        return SanitizeResult(cleaned=cleaned, blocked=True, reason="suspicious_prompt")

    return SanitizeResult(cleaned=cleaned, blocked=False)
