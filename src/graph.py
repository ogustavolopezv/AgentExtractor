
from langgraph.graph import StateGraph, START, END

def ruta_tras_modelo(estado: EstadoEdder) -> str:
    if estado["pasos"] >= 6:
        return "fin"                      # condición de paro por límite de pasos
    ultimo = estado["mensajes"][-1]
    if not getattr(ultimo, "tool_calls", None):
        return "fin"                      # el modelo ya no pide herramientas
    if any(c["name"] in ("escribir_hoja", "crear_evento") for c in ultimo.tool_calls):
        return "aprobacion"               # escritura requiere interrupt
    return "herramientas"

grafo = StateGraph(EstadoEdder)
grafo.add_node("modelo", llamar_modelo)
grafo.add_node("herramientas", ejecutar_herramientas)
grafo.add_node("aprobacion", punto_aprobacion)   # usa interrupt()
grafo.add_edge(START, "modelo")
grafo.add_conditional_edges("modelo", ruta_tras_modelo,
    {"herramientas": "herramientas", "aprobacion": "aprobacion", "fin": END})
grafo.add_edge("herramientas", "modelo")
grafo.add_edge("aprobacion", "herramientas")
app = grafo.compile(checkpointer=checkpointer, store=store)
