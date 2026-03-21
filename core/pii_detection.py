import re

# USING REGEX FOR PII PARAMETERS
PII_PATTERNS = {
    "email": r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
    "phone_number": r"\b(\+?\d{1,3}[-.\s]?)?(\(?\d{3}\)?[-.\s]?)?\d{3}[-.\s]?\d{4}\b",
    "name": r"\b([A-Z][a-z]+(?:\s[A-Z][a-z]+)*)\b",
}

def pii_detect(text):
    result = {
        key: re.findall(pattern, text)
        for key, pattern in PII_PATTERNS.items()
    }
    return result