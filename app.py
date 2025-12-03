import streamlit as st
from graph.workflow import ejecutar_workflow

import os
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

# --- Configuración de tema ---
st.set_page_config(
    page_title="Travel Planner AI", layout="wide", initial_sidebar_state="expanded"
)

# Selección de modo visual
modo = st.sidebar.radio("Modo visual", ["Claro", "Oscuro"], index=0)
if modo == "Oscuro":
    PRIMARY_COLOR = "#006d77"
    SECONDARY_COLOR = "#83c5be"
    ACCENT_COLOR = "#edf6f9"
    BG_GRADIENT = "linear-gradient(135deg, #006d77 0%, #264653 100%)"
    CARD_COLOR = "#2a9d8f"
    TEXT_LIGHT = "#edf6f9"
    SCROLLBAR_COLOR = "#e29578"
else:
    PRIMARY_COLOR = "#edf6f9"
    SECONDARY_COLOR = "#006d77"
    ACCENT_COLOR = "#e29578"
    BG_GRADIENT = "linear-gradient(135deg, #edf6f9 0%, #83c5be 100%)"
    CARD_COLOR = "#ffffff"
    TEXT_LIGHT = "#264653"
    SCROLLBAR_COLOR = "#2a9d8f"

st.markdown(
    f"""
    <style>
    body {{
        background: {BG_GRADIENT};
        color: {TEXT_LIGHT};
        transition: background 0.7s;
    }}
    .main, .stApp {{
        background: {BG_GRADIENT};
        transition: background 0.7s;
    }}
    .stTextInput > div input {{ 
        background: {CARD_COLOR}; 
        color: {TEXT_LIGHT}; 
        border-radius: 10px;
        border: 2px solid {SECONDARY_COLOR};
    }}
    .stButton>button {{
        background-color: {SECONDARY_COLOR};
        color: white;
        font-weight: bold;
        border: none;
        border-radius: 8px;
        padding: 0.5em 2em;
        transition: background 0.3s;
    }}
    .stButton>button:hover {{
        background-color: {ACCENT_COLOR};
        color: {PRIMARY_COLOR};
    }}
    ::-webkit-scrollbar {{
        width: 8px;
        background: {CARD_COLOR};
    }}
    ::-webkit-scrollbar-thumb {{
        background: {SCROLLBAR_COLOR};
        border-radius: 10px;
    }}
    h1, h2, h3, h4 {{
        color: {ACCENT_COLOR};
        font-family: 'Urbanist', 'Inter', sans-serif;
    }}
    .custom-card {{
        background-color: {CARD_COLOR};
        border-radius: 18px;
        padding: 1em;
        margin-bottom: 1.5em;
        box-shadow: 1px 2px 18px #0002;
        color: {TEXT_LIGHT};
        animation: fadeInUp 0.9s;
    }}
    @keyframes fadeInUp {{
        0% {{transform: translateY(25px); opacity: 0;}}
        100% {{transform: translateY(0); opacity: 1;}}
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    "<h1 style='text-align: center;'>✈️ Travel Planner AI</h1>", unsafe_allow_html=True
)
st.markdown(
    "<h3 style='text-align: center;'>Tu agente de viajes personal con Gemini</h3>",
    unsafe_allow_html=True,
)
st.markdown("<hr>", unsafe_allow_html=True)

# --- Configuración de API Key ---
st.sidebar.subheader("🔑 Configuración")
api_key_env = os.getenv("GOOGLE_API_KEY")
api_key_input = st.sidebar.text_input(
    "Google Gemini API Key",
    value=api_key_env if api_key_env else "",
    type="password",
    help="Introduce tu API Key de Google AI Studio.",
)

if not api_key_input:
    st.warning("⚠️ Por favor, introduce tu Google API Key en la barra lateral.")

# --- Memoria rápida para historial ---
if "historial" not in st.session_state:
    st.session_state["historial"] = []
if "logs" not in st.session_state:
    st.session_state["logs"] = []
# if "modo_visual" not in st.session_state:
#     st.session_state["modo_visual"] = modo

# --- Entrada principal del usuario ---
with st.container():
    user_prompt = st.text_input(
        "¿Cuál es tu viaje soñado?",
        placeholder="Ejemplo: Quiero ir a Japón 10 días en primavera, presupuesto medio...",
        key="main_input",
        disabled=not api_key_input,
    )
    buscar_btn = st.button(
        "Planificar Viaje", use_container_width=True, disabled=not api_key_input
    )

# --- Procesamiento del workflow ---
if buscar_btn and user_prompt.strip() and api_key_input:
    with st.spinner("Los agentes están planificando tu aventura..."):
        # Simula logs detallados
        st.session_state["logs"] = [
            {
                "paso": "Agente Explorador",
                "descripcion": "Buscando destinos, clima y atracciones...",
            },
            {"paso": "Router", "descripcion": "Validando opciones encontradas..."},
            {
                "paso": "Agente Planificador",
                "descripcion": "Diseñando itinerario y calculando presupuesto...",
            },
            {"paso": "Finalizando", "descripcion": "Generando plan de viaje final..."},
        ]

        try:
            resultado = ejecutar_workflow(user_prompt.strip(), api_key_input)

            st.session_state["historial"].append(
                {
                    "prompt": user_prompt,
                    "resultado": resultado,
                    "logs": st.session_state["logs"].copy(),
                }
            )

            st.balloons()
            st.markdown(
                f"<div class='custom-card'><h2>🗺️ Tu Itinerario:</h2><p>{resultado}</p></div>",
                unsafe_allow_html=True,
            )
            st.success("¡Viaje planificado!")

        except Exception as e:
            st.error(f"Ocurrió un error: {str(e)}")

elif buscar_btn and not api_key_input:
    st.error("❌ Debes proporcionar una API Key válida.")
else:
    st.markdown(
        "<div class='custom-card' style='text-align:center;'>Introduce tu destino para comenzar.</div>",
        unsafe_allow_html=True,
    )

# --- Historial ---
st.sidebar.subheader("📜 Historial de Viajes")
if st.session_state["historial"]:
    for idx, item in enumerate(reversed(st.session_state["historial"])):
        with st.sidebar.expander(
            f"Viaje {len(st.session_state['historial']) - idx}: {item['prompt'][:20]}..."
        ):
            st.write(item["resultado"])
else:
    st.sidebar.info("Aún no has planificado ningún viaje.")

# --- Visualización de logs ---
st.markdown("<hr>", unsafe_allow_html=True)
if st.session_state["logs"]:
    st.markdown("<h4>🔍 Logs de ejecución multiagente</h4>")
    for log in st.session_state["logs"]:
        st.markdown(
            f"<div class='custom-card' style='background:#222;'>Paso: <strong>{log['paso']}</strong><br>{log['descripcion']}</div>",
            unsafe_allow_html=True,
        )

# --- Pie de página profesional y animado ---
st.markdown(
    "<hr><div style='text-align:center;font-size:0.95em;color:#aaa;'><strong>Proyecto académico</strong> · Powered by LangChain, LangGraph & Streamlit · <span style='color:#f72585;'>2025</span>",
    unsafe_allow_html=True,
)

# --- Footer animado extra ---
# st.markdown(
#     "<div style='text-align:center; font-size:0.90em; margin-top:12px;'>🌈 <span style='color:#4cc9f0;'>Innova, experimenta y destaca como los mejores frontenders.</span></div>",
#     unsafe_allow_html=True,
# )
