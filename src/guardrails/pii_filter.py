import re

PATRONES_PII = {
    "correo": re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"),
    "telefono": re.compile(r"\+?\d[\d\s-]{7,}\d"),
}

def enmascarar_pii(texto: str) -> tuple[str, int]:
    total = 0
    for nombre, patron in PATRONES_PII.items():
        texto, n = patron.subn(f"[{nombre.upper()}]", texto)
        total += n
    return texto, total
