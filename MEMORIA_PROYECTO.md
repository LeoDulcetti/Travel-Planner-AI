# Memoria del Proyecto: Orquestación de Agentes con LangChain y LangGraph

## 1. Parte Teórica

### ¿Qué es un agente en IA?

En términos generales, un **agente de Inteligencia Artificial** es un sistema autónomo capaz de percibir su entorno, razonar sobre él y tomar acciones para lograr un objetivo específico. A diferencia de un modelo pasivo que solo responde preguntas, un agente tiene "agencia": puede decidir qué pasos seguir, usar herramientas externas y evaluar sus propios resultados.

### ¿Qué es un agente en LangChain?

En el ecosistema de **LangChain**, un agente es una construcción que utiliza un Modelo de Lenguaje (LLM) como motor de razonamiento. El LLM recibe una entrada y decide si necesita realizar alguna acción (como buscar en internet o calcular algo) antes de responder. LangChain proporciona la estructura para que el LLM pueda "llamar" a estas herramientas y procesar sus respuestas en un bucle de pensamiento-acción.

### ¿Qué es una "tool" y cómo se asocia a un agente?

Una **tool** (herramienta) es una función o interfaz que conecta al agente con el mundo exterior. Los LLMs están limitados a su entrenamiento, pero las tools les permiten acceder a información en tiempo real (Google Search), realizar cálculos matemáticos, o interactuar con bases de datos. Se asocian al agente proporcionándole una descripción textual de qué hace la herramienta; el LLM usa esta descripción para decidir cuándo y cómo usarla.

### ¿Qué es LangGraph y para qué sirve la orquestación?

**LangGraph** es una librería construida sobre LangChain diseñada para crear flujos de trabajo cíclicos y controlados, ideales para sistemas multi-agente. Permite definir la orquestación de agentes mediante un grafo donde:

* **Nodos**: Representan acciones o agentes específicos.
* **Edges (Aristas)**: Definen el flujo de control entre nodos.
* **Estado**: Una memoria compartida que persiste y se transforma a medida que el flujo avanza.

La orquestación sirve para coordinar múltiples agentes especializados (ej. uno busca, otro escribe), permitiendo resolver tareas complejas que un solo agente no podría manejar eficientemente.

---

## 2. Explicación del Código Implementado

### Caso de Uso: Travel Planner AI

Hemos desarrollado un asistente de viajes compuesto por dos agentes especializados que colaboran para crear itinerarios personalizados.

### A. Definición de Herramientas (`tools/tools.py`)

Hemos implementado funciones que sirven como herramientas para los agentes:

```python
from langchain_community.tools import DuckDuckGoSearchRun

def busqueda_web(query: str) -> str:
    """
    Realiza una búsqueda real en la web utilizando DuckDuckGo.
    Args:
        query (str): La consulta de búsqueda.
    Returns:
        str: Resumen de los resultados encontrados.
    """
    try:
        search = DuckDuckGoSearchRun()
        return search.run(query)
    except Exception as e:
        return f"Error en búsqueda web: {str(e)}"


def calculadora_presupuesto(datos: str) -> str:
    """
    Estima un presupuesto básico de viaje.
    Args:
        datos (str): String con formato "dias, personas, estilo".
                     Ejemplo: "7, 2, economico" o "10, 4, lujo".
    Returns:
        str: Estimación de costos.
    """
    try:
        partes = datos.split(",")
        if len(partes) < 3:
            return "Error: Formato incorrecto. Usa 'dias, personas, estilo'."

        dias = int(partes[0].strip())
        personas = int(partes[1].strip())
        estilo = partes[2].strip().lower()

        # Costos base aproximados por día por persona (USD)
        costos_base = {"economico": 50, "medio": 150, "lujo": 400}

        costo_diario = costos_base.get(estilo, 100)  # Default medio
        total = dias * personas * costo_diario

        return f"Presupuesto Estimado ({estilo}): ${total} USD total para {personas} personas por {dias} días."
    except Exception as e:
        return f"Error al calcular presupuesto: {str(e)}"
```

### B. Creación de Agentes (`agents/`)

Usamos `langgraph.prebuilt.create_react_agent` para instanciar agentes que usan el modelo **Gemini 2.0 Flash**.

**1. Agente Explorador (`agents/explorador.py`)**:

```python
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
```

**2. Agente Planificador (`agents/planificador.py`)**:

```python
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.prebuilt import create_react_agent
from tools.tools import busqueda_web, calculadora_presupuesto

def crear_agente_planificador(api_key: str):
    """
    Crea el Agente Diseñador de Itinerarios usando LangGraph.
    Args:
        api_key (str): Clave de API de Google.
    """
    if not api_key:
        raise ValueError("API Key de Google no proporcionada.")

    tools = [busqueda_web, calculadora_presupuesto]

    llm = ChatGoogleGenerativeAI(
        model="gemini-2.0-flash", google_api_key=api_key, temperature=0.5
    )

    # create_react_agent devuelve un CompiledGraph
    agent = create_react_agent(llm, tools)

    return agent
```

### C. Grafo y Orquestación (`graph/workflow.py`)

El corazón del sistema es un `StateGraph` que define cómo interactúan los agentes.

1. **Estado (`State`)**:
    Definimos una clase `State` (diccionario tipado) que actúa como memoria compartida. Contiene:
    * `prompt`: La solicitud original del usuario.
    * `info_destino`: Lo que encontró el Explorador.
    * `itinerario`: El plan final generado por el Planificador.
    * `api_key`: Clave de Google necesaria para los modelos.

2. **Nodos**:
    * `nodo_explorador`: Invoca al Agente Explorador y guarda su hallazgo en `state['info_destino']`.
    * `nodo_planificador`: Lee `info_destino`, invoca al Agente Planificador y guarda el resultado en `state['itinerario']`.

3. **Router (`router_viaje`)**:
    Una función condicional que evalúa el trabajo del Explorador. Si no encontró información relevante o hubo un error, termina el flujo (`final`). Si tuvo éxito, pasa al `nodo_planificador`.

4. **Flujo**:
    `Inicio` -> `Explorador` -> (Condición) -> `Planificador` -> `Final`.

### D. Interfaz de Usuario (`app.py`)

Desplegamos el sistema usando **Streamlit**:

* **Configuración**: Permite ingresar la `GOOGLE_API_KEY` en la barra lateral o cargarla desde `.env`.
* **Interacción**: Un campo de texto recoge el "viaje soñado" del usuario.
* **Ejecución**: Al pulsar "Planificar", llama a `ejecutar_workflow`.
* **Visualización**: Muestra logs simulados del proceso y presenta el itinerario final en una tarjeta visual atractiva. También mantiene un historial de sesiones.

---

## 3. Conclusión

Este proyecto demuestra cómo la descomposición de tareas en agentes especializados (Exploración vs. Planificación), orquestados mediante un grafo de estados (LangGraph) y potenciados por modelos de última generación (Gemini 2.0), permite resolver problemas complejos de manera estructurada y eficiente.
