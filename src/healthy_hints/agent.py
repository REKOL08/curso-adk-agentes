"""Agente multiherramienta del curso ADK (versión propia del codelab).

Dos herramientas de función: clima (datos de ejemplo, no reales) y hora actual
por ciudad. El agente decide cuál usar según la pregunta.
"""
import datetime
import os
from zoneinfo import ZoneInfo

from google.adk.agents import Agent

# Datos de ejemplo para practicar (no son mediciones reales).
CLIMA_EJEMPLO = {
    "pereira": "nublado, 22 °C",
    "bogota": "fresco y con lluvia ligera, 14 °C",
    "new york": "soleado, 25 °C",
}

ZONAS = {
    "pereira": "America/Bogota",
    "bogota": "America/Bogota",
    "new york": "America/New_York",
}


def _normalizar(ciudad: str) -> str:
    return ciudad.strip().lower().replace("á", "a").replace("é", "e").replace("í", "i").replace("ó", "o").replace("ú", "u")


def get_weather(city: str) -> dict:
    """Devuelve el clima de ejemplo de una ciudad.

    Args:
        city (str): Nombre de la ciudad.

    Returns:
        dict: status y report, o status y error_message si no hay datos.
    """
    clave = _normalizar(city)
    if clave in CLIMA_EJEMPLO:
        return {"status": "success", "report": f"Clima de ejemplo en {city}: {CLIMA_EJEMPLO[clave]}."}
    return {"status": "error", "error_message": f"No tengo datos de clima para '{city}'."}


def get_current_time(city: str) -> dict:
    """Devuelve la hora actual en una ciudad conocida.

    Args:
        city (str): Nombre de la ciudad.

    Returns:
        dict: status y report, o status y error_message si no conoce la zona horaria.
    """
    clave = _normalizar(city)
    if clave not in ZONAS:
        return {"status": "error", "error_message": f"No conozco la zona horaria de '{city}'."}
    ahora = datetime.datetime.now(ZoneInfo(ZONAS[clave]))
    return {"status": "success", "report": f"Hora actual en {city}: {ahora.strftime('%Y-%m-%d %H:%M:%S %Z%z')}."}


root_agent = Agent(
    # El codelab usa gemini-2.5-flash, pero la API devuelve 404 para cuentas nuevas (2026-12-09).
    # Alias que sí respondió con esta clave; se puede cambiar con GEMINI_MODEL.
    model=os.environ.get("GEMINI_MODEL", "gemini-flash-latest"),
    name="healthy_hints_agent",
    description="Agente que responde sobre el clima y la hora de algunas ciudades.",
    instruction=(
        "Eres un asistente amable. Responde en español y breve. "
        "Usa get_weather para preguntas de clima y get_current_time para preguntas de hora. "
        "Si la pregunta pide ambas cosas, usa las dos herramientas. "
        "Si una herramienta devuelve error, dilo con honestidad y no inventes datos."
    ),
    tools=[get_weather, get_current_time],
)
