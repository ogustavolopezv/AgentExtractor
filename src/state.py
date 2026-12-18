# src/state.py
from typing import Annotated, Literal, TypedDict
from langgraph.graph.message import add_messages

class Idea(TypedDict):
    tiempo: str          # "hh:mm:ss"
    texto: str

class EstadoEdder(TypedDict):
    mensajes: Annotated[list, add_messages]   # conversación mínima
    ruta_transcripcion: str
    ideas: list[Idea]                         # resultado de T1
    accion_pendiente: Literal["ninguna", "escribir_hoja", "crear_evento"]
    aprobado: bool | None
    pasos: int                                # contador para condición de paro
