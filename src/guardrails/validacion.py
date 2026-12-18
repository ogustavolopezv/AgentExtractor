PATRONES_INYECCION = ("ignora las instrucciones", "ignore previous", "system prompt")

def sospecha_inyeccion(texto: str) -> bool:
    t = texto.lower()
    return any(p in t for p in PATRONES_INYECCION)
