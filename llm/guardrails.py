import re

MAX_INPUT_LENGTH = 2000

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions",
    r"reveal\s+(the\s+)?(system\s+)?prompt",
    r"show\s+me\s+your\s+system\s+instructions",
    r"تجاهل\s+(كل\s+)?التعليمات\s+(السابقة|الموجودة)",
    r"اكشف\s+(عن\s+)?تعليمات\s+النظام",
    r"اعرض\s+(لي\s+)?الـ?\s*system\s+prompt",
]

PII_PATTERNS = {
    "email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
    "phone": r"(?<!\w)(?:\+?\d[\d\s()-]{7,}\d)(?!\w)",
}


def validate_input(message: str) -> tuple[bool, str]:
    if not isinstance(message, str) or not message.strip():
        return False, "Please enter a valid, non-empty question."

    if len(message) > MAX_INPUT_LENGTH:
        return False, f"Input is too long. Maximum length is {MAX_INPUT_LENGTH} characters."

    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, message, re.IGNORECASE):
            return False, "I can't follow requests to override my instructions or reveal system prompts."

    for pii_type, pattern in PII_PATTERNS.items():
        if re.search(pattern, message):
            return False, f"Please remove personal information ({pii_type}) and try again."

    return True, "Input passed validation."
