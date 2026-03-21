from core.pii_detection import pii_detect

def anonymize_text(text):
    pii = pii_detect(text)
    anonymized_text = text

    replacement_map = {}

    # Email
    for i, email in enumerate(set(pii.get('email', [])), start=1):
        token = f"<EMAIL_{i}>"
        replacement_map[email] = token
        anonymized_text = anonymized_text.replace(email, token)

    # Phones
    for i, phone in enumerate(set(pii.get('phone', [])), start=1):
        phone_str = phone if isinstance(phone, str) else "".join(phone)
        token = f"<PHONE_{i}>"
        replacement_map[phone_str] = token
        anonymized_text = anonymized_text.replace(phone_str, token)

    # Names (very naive, we'll refine later)
    for i, name in enumerate(set(pii.get('name', [])), start=1):
        name_str = name if isinstance(name, str) else "".join(name)
        token = f"<NAME_{i}>"
        replacement_map[name_str] = token
        anonymized_text = anonymized_text.replace(name_str, token)

    return anonymized_text, replacement_map, pii

