# 01 · ADK: de los conceptos básicos a los agentes multiherramienta

Fuente: <https://codelabs.developers.google.com/multi-tool-ai-agent-adk> · Practicado el 2026-12-09. **Estado: en curso** (agente y herramientas hechos; faltan el paso «Integración de SDK» y la ejecución en Cloud Shell).

## Qué enseña el codelab (resumen propio)
Pasos: requisitos (proyecto de Cloud con facturación + Cloud Shell), instalar ADK (`pip install google-adk`), crear una clave en AI Studio, crear un agente de muestra con `adk create` y ejecutarlo con `adk run` (CLI) o web, y añadir **herramientas de función** (`get_weather`, `get_current_time`). Tipos de herramientas en ADK: de función (tu código), integradas (Búsqueda de Google, intérprete de código…) y agentes como herramienta. La **instrucción** del agente es lo más importante: ahí le dices en lenguaje natural qué hacer y cuándo usar cada herramienta.

## Lo que construí (`src/healthy_hints/agent.py`)
Versión propia, no copia del codelab: dos herramientas de función (`get_weather` con datos de **ejemplo** para Pereira, Bogotá y New York, y `get_current_time` con zonas horarias reales) y un `root_agent` (`google.adk.agents.Agent`) con instrucciones en español. Comprobado en local que importa y que las funciones devuelven lo esperado (sin llamar al modelo).

## Resultados reales (ejecutado en GitHub Actions con la clave propia)
Ejecución con las dos primeras preguntas: <https://github.com/REKOL08/curso-adk-agentes/actions/runs/48365616941> (la cancelé yo mientras reintentaba la tercera; las dos primeras ya habían salido).
1. «¿Cómo está el clima en Pereira?» → usó `get_weather`: nublado, 22 °C (el dato de ejemplo).
2. «¿Qué hora es en Bogotá y cómo está el clima allá?» → usó **las dos herramientas**: dio la hora real de Bogotá (12:51 del 9 dic 2026, coherente con la hora local) y el clima de ejemplo.

Pregunta sobre una ciudad sin datos: <https://github.com/REKOL08/curso-adk-agentes/actions/runs/48367633779>
3. «¿Cómo está el clima en Lima?» → la herramienta devolvió error y el agente dijo que no tiene datos de clima para Lima, sin inventarlos.

## Hallazgos y diferencias con el codelab
- **Modelo:** el codelab usa `gemini-2.5-flash`, pero la API devolvió **404** («ya no está disponible para usuarios nuevos»). Usé el alias `gemini-flash-latest` (configurable con `GEMINI_MODEL`). La propia API sugirió `gemini-3.5-flash-lite`; no lo probé.
- **503 por alta demanda:** el modelo falló varias veces de forma temporal; los workflows reintentan.
- **Sin Cloud Shell ni facturación:** el codelab pide un proyecto con facturación y Cloud Shell; yo ejecuté en GitHub Actions con una clave del nivel gratuito. Esa parte no se practicó como el codelab la plantea.
- **Variable de entorno:** ADK leyó `GOOGLE_API_KEY` (la clave se guarda como secreto `GEMINI_API_KEY` y el workflow la pasa con ese nombre).
- No hice `adk create` ni la interfaz web (`adk web`).

## Pendiente
Leer y practicar el paso «Integración de SDK»; probar `adk web` en local; decidir si pasar a `gemini-3.5-flash-lite`.
