from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.prebuilt import create_react_agent
from tools.tools import busqueda_web


def crear_agente_explorador(api_key: str):
    """
    Crea el Agente Explorador de Destinos usando LangGraph.
    Args:
        api_key (str): Clave de API de Google.
    """
    if not api_key:
        raise ValueError("API Key de Google no proporcionada.")

    tools = [busqueda_web]

    llm = ChatGoogleGenerativeAI(
        model="gemini-2.0-flash", google_api_key=api_key, temperature=0.3
    )

    # create_react_agent devuelve un CompiledGraph
    agent = create_react_agent(llm, tools)

    return agent


if __name__ == "__main__":
    try:
        print("Agente Explorador (LangGraph) listo.")
    except Exception as e:
        print(f"Error: {e}")
