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
