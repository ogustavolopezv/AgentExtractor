HERRAMIENTAS_PERMITIDAS = {"extraer_ideas", "escribir_hoja", "crear_evento"}
ACCIONES_CON_APROBACION = {"escribir_hoja", "crear_evento"}

def verificar_herramienta(nombre: str) -> None:
    if nombre not in HERRAMIENTAS_PERMITIDAS:
        raise PermissionError(f"Herramienta no permitida: {nombre}")
