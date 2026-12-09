"""Pruebas de regresion de los errores encontrados al revisar el proyecto (9 de diciembre de 2026).

R01, R02, R04, R06, R07 y R08 fallaban con el codigo anterior y pasan con el corregido.
R03 y R05 son de control: comprueban que la correccion no rompio lo que ya funcionaba.
No usan red ni clave.
"""

from app.agente import MAX_HERRAMIENTAS, Agente
from app.declaraciones import DECLARACIONES
from app.guardia import cifras_sin_respaldo, numeros
from app.herramientas import buscar_material, estado_obra

_C02 = [{"herramienta": "cotizar", "resultado": {"precio_unitario": 215, "cantidad": 20, "total": 4300}}]


def _modelo_terco(historial, sistema, declaraciones):
    """Siempre pide otra herramienta: sirve para probar el limite."""
    return {"tipo": "herramienta", "nombre": "buscar_material", "argumentos": {"texto": "cemento"}}


def _modelo_que_falla(historial, sistema, declaraciones):
    raise ConnectionError("sin red")


def _historiales_enviados(preguntas):
    """Corre varias preguntas seguidas y devuelve lo que se mando al modelo en cada llamada."""
    enviados = []

    def modelo(historial, sistema, declaraciones):
        enviados.append([dict(m) for m in historial])
        if historial[-1]["rol"] == "herramienta":
            return {"tipo": "texto", "texto": "Listo."}
        return {"tipo": "herramienta", "nombre": "buscar_material", "argumentos": {"texto": "cemento"}}

    agente = Agente(modelo, DECLARACIONES)
    for pregunta in preguntas:
        agente.responder(pregunta)
    return enviados


def pruebas_regresion():
    pruebas = []

    def registrar(clave, ok, detalle):
        pruebas.append({"id": clave, "ok": bool(ok), "detalle": detalle})

    registrar(
        "R01",
        cifras_sin_respaldo("Total: $4,300.00 MXN", "Necesito 20 sacos", _C02) == [],
        "La guardia acepta un total correcto escrito como $4,300.00 (antes marcaba 00 como inventado).",
    )
    registrar(
        "R02",
        numeros("1,234,567 y 14.50") == ["1234567", "14.5"],
        "La guardia lee 1,234,567 como una sola cifra y 14.50 igual que 14.5.",
    )
    registrar(
        "R03",
        cifras_sin_respaldo("Total: 4300. Cargo extra: 99999.", "Necesito 20 sacos", _C02) == ["99999"],
        "Control: la guardia sigue marcando una cifra inventada (99999).",
    )
    obra = estado_obra("Muéstrame cómo va la bodega norte")
    registrar(
        "R04",
        obra.get("ok") and obra["obra"]["clave"] == "OB-03",
        "«Muéstrame cómo va la bodega norte» devuelve la bodega (antes devolvía Casa muestra Los Pinos).",
    )
    materiales = buscar_material("¿Cuánto cuesta el saco de cemento gris?")["materiales"]
    registrar(
        "R05",
        materiales and materiales[0]["clave"] == "CEM-01",
        "Al buscar «saco de cemento gris», el cemento sale primero porque comparte más palabras (control: antes dependía del orden del catálogo).",
    )
    limite = Agente(_modelo_terco, DECLARACIONES).responder("¿Cuánto cuesta el cemento?")
    registrar(
        "R06",
        len(limite["resultados"]) == MAX_HERRAMIENTAS and not limite["entregable"],
        f"Un modelo que siempre pide herramientas se detiene en {MAX_HERRAMIENTAS} (antes ejecutaba 5).",
    )
    enviados = _historiales_enviados(["uno", "dos", "tres", "cuatro", "cinco"])
    vistos = []

    def terco_que_mira(historial, sistema, declaraciones):
        vistos.append(historial[0].get("texto"))
        return _modelo_terco(historial, sistema, declaraciones)

    Agente(terco_que_mira, DECLARACIONES).responder("pregunta larga")
    registrar(
        "R07",
        all(h and h[0]["rol"] == "usuario" for h in enviados) and set(vistos) == {"pregunta larga"},
        "Lo que se manda al modelo empieza siempre con una pregunta y nunca pierde la pregunta actual, "
        "aunque use las 4 herramientas.",
    )
    agente = Agente(_modelo_que_falla, DECLARACIONES)
    caida = agente.responder("¿Cuánto cuesta el cemento?")
    registrar(
        "R08",
        not caida["entregable"] and "error" in caida and agente.historial == [],
        "Si el modelo falla (red, cuota, clave), el agente responde un aviso y no deja la memoria a medias.",
    )
    return pruebas
