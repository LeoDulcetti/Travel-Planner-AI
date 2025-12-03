from langgraph.graph import StateGraph
from agents.explorador import crear_agente_explorador
from agents.planificador import crear_agente_planificador


# Estado compartido para el workflow de viajes
class State(dict):
    prompt: str
    api_key: str
    info_destino: str
    itinerario: str
    error: str


def nodo_inicio(state):
    state.setdefault("info_destino", "")
    state.setdefault("itinerario", "")
    state.setdefault("error", "")
    return state


def nodo_explorador(state):
    try:
        api_key = state.get("api_key")
        if not api_key:
            state["error"] = "Falta API Key de Google."
            return state

        agente = crear_agente_explorador(api_key)
        prompt_usuario = state["prompt"]

        # El explorador busca opciones generales
        prompt_exploracion = (
            f"El usuario quiere planificar un viaje: '{prompt_usuario}'.\n"
            "Tu tarea es buscar 3 opciones de destinos o actividades que encajen.\n"
            "Incluye información sobre clima típico y atracciones principales."
        )

        # LangGraph agent invoke
        response = agente.invoke({"messages": [("user", prompt_exploracion)]})
        # El último mensaje es la respuesta del asistente
        resultado = response["messages"][-1].content

        state["info_destino"] = resultado
    except Exception as e:
        state["error"] = f"Error en exploración: {str(e)}"
    return state


def nodo_planificador(state):
    try:
        if state.get("error"):
            return state

        api_key = state.get("api_key")
        agente = crear_agente_planificador(api_key)
        info_previa = state["info_destino"]
        prompt_original = state["prompt"]

        # El planificador arma el itinerario
        prompt_planificacion = (
            f"Basado en esta información de destinos:\n{info_previa}\n"
            f"Y la solicitud original: '{prompt_original}'\n"
            "Crea un itinerario detallado día por día.\n"
            "Si es posible, estima un presupuesto aproximado usando la herramienta de calculadora."
        )

        # LangGraph agent invoke
        response = agente.invoke({"messages": [("user", prompt_planificacion)]})
        resultado = response["messages"][-1].content

        state["itinerario"] = resultado
    except Exception as e:
        state["error"] = f"Error en planificación: {str(e)}"
    return state


def router_viaje(state):
    if state.get("error"):
        return "final"

    info = state.get("info_destino", "")
    # Si no encontró nada relevante, cortamos
    if not info or len(info) < 50 or "no encontré" in info.lower():
        if not state.get("error"):
            state["itinerario"] = f"No pude encontrar destinos adecuados. Info: {info}"
        return "final"

    return "planificador"


def nodo_final(state):
    return state


# Grafo
graph = StateGraph(State)
graph.add_node("inicio", nodo_inicio)
graph.add_node("explorador", nodo_explorador)
graph.add_node("planificador", nodo_planificador)
graph.add_node("final", nodo_final)

graph.add_edge("inicio", "explorador")

graph.add_conditional_edges(
    "explorador", router_viaje, {"planificador": "planificador", "final": "final"}
)

graph.add_edge("planificador", "final")
graph.set_entry_point("inicio")


def ejecutar_workflow(prompt: str, api_key: str):
    state_inicial = State({"prompt": prompt, "api_key": api_key})
    app = graph.compile()
    resultado = app.invoke(state_inicial)

    if resultado.get("error"):
        return f"⚠️ Error: {resultado['error']}"

    return resultado.get("itinerario", resultado.get("info_destino", "Sin resultado."))
