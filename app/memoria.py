def agregar(historial, mensaje):
    historial.append(mensaje)


def recortar(historial, max_mensajes):
    """Los ultimos mensajes, sin empezar a la mitad de un turno.

    Lo que se manda al modelo siempre empieza con una pregunta del usuario: un turno
    del modelo o un resultado de herramienta sin su peticion confunden al modelo y
    la API de Gemini puede rechazarlos. Si la pregunta actual ya uso tantas
    herramientas que no cabe en la ventana, se conserva completa desde su pregunta.
    """
    if max_mensajes <= 0 or not historial:
        return []
    inicio = max(0, len(historial) - max_mensajes)
    while inicio < len(historial) and historial[inicio]["rol"] != "usuario":
        inicio += 1
    if inicio == len(historial):
        inicio = max((i for i, m in enumerate(historial) if m["rol"] == "usuario"), default=0)
    return list(historial[inicio:])
