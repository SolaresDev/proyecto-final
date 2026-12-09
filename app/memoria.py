def agregar(historial, mensaje):
    historial.append(mensaje)


def recortar(historial, max_mensajes):
    if max_mensajes <= 0:
        return []
    return list(historial[-max_mensajes:])
