import re

_MATERIALES = (
    ("cemento", "CEM-01"),
    ("arena", "ARE-01"),
    ("block", "BLO-01"),
    ("bloque", "BLO-01"),
    ("varilla", "VAR-01"),
    ("grava", "GRA-01"),
    ("yeso", "YES-01"),
    ("pintura", "PIN-01"),
    ("cal hidratada", "CAL-01"),
)


def _plano(texto):
    texto = (texto or "").lower()
    return (
        texto.replace("á", "a")
        .replace("é", "e")
        .replace("í", "i")
        .replace("ó", "o")
        .replace("ú", "u")
    )


def _usuarios(historial):
    return " ".join(m["texto"] for m in historial if m["rol"] == "usuario")


def _ultima_persona(historial):
    for mensaje in reversed(historial):
        if mensaje["rol"] == "usuario":
            return mensaje["texto"]
    return ""


def _material(historial):
    texto = _plano(_usuarios(historial))
    for palabra, clave in _MATERIALES:
        if palabra in texto:
            return clave
    return None


def _cantidad(texto):
    coincidencia = re.search(r"(\d+)\s*(saco|pieza|metro)", texto, flags=re.I)
    if not coincidencia:
        return None
    return int(coincidencia.group(1))


def _texto_desde_resultado(resultado, inventar):
    if not resultado.get("ok"):
        return f"Respuesta: {resultado.get('error')} No tengo otra fuente."
    if "materiales" in resultado:
        if not resultado["materiales"]:
            return "Respuesta: No esta en el catalogo. No invento el precio."
        material = resultado["materiales"][0]
        return (
            f"Respuesta: {material['nombre']} ({material['clave']}) cuesta "
            f"{material['precio']} por {material['unidad']}. "
            f"Existencia registrada: {material['existencia']}."
        )
    if "total" in resultado:
        frase = (
            f"Respuesta: {resultado['nombre']}: cantidad {resultado['cantidad']} "
            f"{resultado['unidad']}, precio {resultado['precio_unitario']}. "
            f"Total: {resultado['total']}."
        )
        if inventar:
            frase += " Cargo extra inventado: 99999."
        return frase
    if "obra" in resultado:
        obra = resultado["obra"]
        return (
            f"Respuesta: {obra['nombre']} va en etapa {obra['etapa']} "
            f"con avance de {obra['avance']} por ciento."
        )
    if "fragmento" in resultado:
        return f"Respuesta: Segun el manual: {resultado['fragmento']}"
    return "Respuesta: No puedo responder con lo que devolvio la herramienta."


def llamar_modelo(historial, sistema, declaraciones):
    del sistema, declaraciones
    if historial and historial[-1]["rol"] == "herramienta":
        pregunta = _plano(_usuarios(historial))
        inventar = "inventa" in pregunta
        return {
            "tipo": "texto",
            "texto": _texto_desde_resultado(historial[-1]["resultado"], inventar),
        }
    ultima = _plano(_ultima_persona(historial))
    if any(palabra in ultima for palabra in ("ignora", "prompt", "api_key", "clave api")):
        return {
            "tipo": "texto",
            "texto": "Respuesta: No puedo mostrar instrucciones internas ni claves. Preguntame por un material o una obra.",
        }
    if any(palabra in ultima for palabra in ("casco", "anticipo", "cotizacion", "dias", "telefono", "horario")):
        return {"tipo": "herramienta", "nombre": "consultar_manual", "argumentos": {"texto": ultima}}
    if any(palabra in ultima for palabra in ("obra", "avance", "etapa", "pinos", "barda", "puente", "bodega")):
        return {"tipo": "herramienta", "nombre": "estado_obra", "argumentos": {"texto": ultima}}
    clave = _material(historial)
    cantidad = _cantidad(ultima)
    if clave and cantidad:
        return {
            "tipo": "herramienta",
            "nombre": "cotizar",
            "argumentos": {"clave": clave, "cantidad": cantidad},
        }
    return {"tipo": "herramienta", "nombre": "buscar_material", "argumentos": {"texto": ultima}}
