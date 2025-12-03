# Travel Planner AI

> Aplicación multiagente para planificar viajes usando Google Gemini (via `langchain_google_genai`), `langgraph` y Streamlit.

## Resumen

`Travel Planner AI` es una interfaz web (Streamlit) que orquesta un pequeño workflow multiagente para:
- Explorar posibles destinos y actividades relevantes.
- Generar un itinerario día-a-día con una estimación de presupuesto.

El proyecto está pensado como prototipo académico y de investigación: combina agentes creados con `langgraph` que usan el modelo `gemini-2.0-flash` (vía `langchain_google_genai`) y herramientas auxiliares para búsquedas web y cálculos rápidos.

## Características principales

- Interfaz web rápida con `Streamlit` (`app.py`).
- Workflow de estados (`graph/workflow.py`) con nodos: `explorador`, `planificador` y `final`.
- Agentes preconfigurados en `agents/` que invocan LLMs y herramientas (`tools/tools.py`).
- Memoria de sesión simple (historial + logs) en UI.

## Requisitos

- Python 3.10+ (recomendado 3.11)
- `pip` y un entorno virtual (recomendado)
- Acceso a Internet (para DuckDuckGo y Google Gemini)
- Una API Key válida de Google AI Studio / Gemini (asignarla a `GOOGLE_API_KEY`)

## Instalación rápida

1. Crear y activar un entorno virtual:

```bash
python -m venv .venv
source .venv/bin/activate
```

2. Instalar dependencias:

```bash
pip install -r requirements.txt
```

3. Configurar la API Key (archivo `.env` o variable de entorno):

```bash
echo "GOOGLE_API_KEY=tu_api_key_aqui" > .env
```

4. Ejecutar la app Streamlit:

```bash
streamlit run app.py
```

Abre `http://localhost:8501` en tu navegador.

## Uso

- En la barra lateral, pega tu `Google Gemini API Key` (o configúrala en `.env`).
- En el campo principal escribe tu solicitud: ejemplo `Quiero ir a Japón 10 días en primavera, presupuesto medio`.
- Pulsa `Planificar Viaje`. La app mostrará logs de ejecución y el itinerario generado.
- El historial queda guardado durante la sesión en `st.session_state['historial']`.

### Comportamiento y mensajes de error

- Si falta la API Key, la UI mostrará una advertencia y deshabilitará la entrada principal.
- Errores que ocurran en el workflow se muestran como mensajes de error en la UI y se registran en el estado.

## Estructura del proyecto

- `app.py`: Interfaz principal de Streamlit. Configura tema, UI, gestión de sesión y llama a `graph/ejecutar_workflow`.
- `MEMORIA_PROYECTO.md`: Documentación de proyecto (memoria académica).
- `requirements.txt`: Lista de dependencias del proyecto.
- `agents/`
  - `explorador.py`: Define `crear_agente_explorador(api_key)` que crea un agente tipo REACT (LangGraph) usando `ChatGoogleGenerativeAI` y la herramienta `busqueda_web`.
  - `planificador.py`: Define `crear_agente_planificador(api_key)` que además incorpora `calculadora_presupuesto` para estimar costes.
- `graph/`
  - `workflow.py`: Define un `StateGraph` con nodos `inicio`, `explorador`, `planificador` y `final`. Función principal `ejecutar_workflow(prompt, api_key)` que compila e invoca el grafo.
- `tools/`
  - `tools.py`: Implementa `busqueda_web(query)` (usa `DuckDuckGoSearchRun`) y `calculadora_presupuesto(datos)` (lógica simple de estimación en USD).

## Cómo funciona el workflow (técnico)

1. `app.py` recibe `prompt` del usuario y la `api_key`.
2. Llama a `ejecutar_workflow(prompt, api_key)` en `graph/workflow.py`.
3. El grafo ejecuta `nodo_explorador`:
   - Crea el agente explorador con la API Key.
   - Envía un prompt de exploración para obtener 2-3 opciones de destino, clima y atracciones.
   - Guarda resultado en `state['info_destino']`.
4. El `router_viaje` decide si pasar a `planificador` o `final`.
5. `nodo_planificador` crea el agente planificador, envía la información previa más la solicitud original y genera un `itinerario` (estimación de presupuesto incluida si es posible).
6. Resultado final: `itinerario` o un mensaje de error.

## Dependencias y notas sobre APIs

- El proyecto usa paquetes que requieren acceso a la red y credenciales (p. ej. `langchain_google_genai`, `langgraph`, `DuckDuckGoSearchRun`).
- Asegúrate de tener la `GOOGLE_API_KEY` con permisos necesarios para el endpoint usado.
- `DuckDuckGoSearchRun` no requiere API key, pero depende de la disponibilidad del servicio y de la librería `langchain_community`.

## Seguridad y buenas prácticas

- No subas tu `.env` ni tu `GOOGLE_API_KEY` al repositorio. Añade un `.gitignore` con al menos:

```
.env
.venv
__pycache__/
```

- Limita los logs sensibles y evita exponer la clave en capturas públicas.

## Despliegue (opciones rápidas)

- Deploy local: `streamlit run app.py`.
- Deploy con Docker: crear un `Dockerfile` que instale las dependencias y ejecute `streamlit run app.py --server.port $PORT`.
- Plataformas: Streamlit Cloud, Heroku (con buildpack), servicios en Docker en VPS o servicios de containers.

## Contribuir

- Haz un fork, crea una rama con tu feature/fix, abre un Pull Request con descripción y pruebas (si aplica).
- Añade tests automatizados y documentación para cambios que modifiquen la lógica del grafo o las herramientas.

## Licencia

Por defecto no se incluye licencia. Si quieres publicar el proyecto públicamente, añade un archivo `LICENSE` (por ejemplo, MIT).

## Contacto

Para dudas o colaboración contacta al autor del proyecto o abre un issue en el repositorio.

---

Archivo creado automáticamente: `README.md`
