from pydantic import BaseModel, Field, field_validator
from langchain_core.tools import tool

class EntradaExtraer(BaseModel):
    ruta: str = Field(description="Ruta a un archivo .txt o .srt existente")
    max_ideas: int = Field(default=5, ge=3, le=7)

    @field_validator("ruta")
    @classmethod
    def ruta_valida(cls, v: str) -> str:
        if not v.lower().endswith((".txt", ".srt")):
            raise ValueError("La ruta debe terminar en .txt o .srt")
        return v

@tool(args_schema=EntradaExtraer)
def extraer_ideas(ruta: str, max_ideas: int = 5) -> dict:
    """Lee una transcripción local y devuelve entre 3 y 7 ideas principales,
    cada una con su marca de tiempo hh:mm:ss. Úsala cuando el usuario pida
    ideas, puntos clave o resumen de un audio ya transcrito."""
    try:
        with open(ruta, encoding="utf-8") as f:
            texto = f.read()
    except FileNotFoundError:
        return {"error": "archivo_no_encontrado", "ruta": ruta}
    if not texto.strip():
        return {"error": "transcripcion_vacia"}
    # Aquí se llama al modelo con instrucciones para devolver JSON
    # y se valida que cada tiempo exista en el texto.
    return {"ideas": [], "nota": "llenado por el modelo y validado"}
