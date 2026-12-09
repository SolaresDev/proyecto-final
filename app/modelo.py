import os

from google import genai
from google.genai import types


_cliente = None


def _cliente_gemini():
    global _cliente
    if _cliente is None:
        _cliente = genai.Client(
            api_key=os.environ["GEMINI_API_KEY"],
            http_options=types.HttpOptions(
                retry_options=types.HttpRetryOptions(
                    attempts=5, initial_delay=2.0, max_delay=30.0
                )
            ),
        )
    return _cliente


def _contents(historial):
    contenidos = []
    for mensaje in historial:
        if mensaje["rol"] == "usuario":
            contenidos.append(
                types.Content(role="user", parts=[types.Part(text=mensaje["texto"])])
            )
        elif mensaje["rol"] == "modelo" and mensaje.get("llamada"):
            llamada = mensaje["llamada"]
            contenidos.append(
                types.Content(
                    role="model",
                    parts=[
                        types.Part(
                            function_call=types.FunctionCall(
                                name=llamada["nombre"], args=llamada["argumentos"]
                            )
                        )
                    ],
                )
            )
        elif mensaje["rol"] == "herramienta":
            contenidos.append(
                types.Content(
                    role="user",
                    parts=[
                        types.Part(
                            function_response=types.FunctionResponse(
                                name=mensaje["nombre"], response=mensaje["resultado"]
                            )
                        )
                    ],
                )
            )
        elif mensaje["rol"] == "modelo":
            contenidos.append(
                types.Content(role="model", parts=[types.Part(text=mensaje["texto"])])
            )
    return contenidos


def llamar_modelo(historial, sistema, declaraciones):
    """Una llamada. El SDK no ejecuta las herramientas: solo las pide."""
    respuesta = _cliente_gemini().models.generate_content(
        model=os.environ.get("GEMINI_MODEL", "gemini-2.5-flash"),
        contents=_contents(historial),
        config=types.GenerateContentConfig(
            system_instruction=sistema,
            tools=[types.Tool(function_declarations=declaraciones)],
            automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
        ),
    )
    partes = respuesta.candidates[0].content.parts or []
    for parte in partes:
        if parte.function_call and parte.function_call.name:
            argumentos = dict(parte.function_call.args or {})
            return {
                "tipo": "herramienta",
                "nombre": parte.function_call.name,
                "argumentos": argumentos,
            }
    return {"tipo": "texto", "texto": respuesta.text or ""}
