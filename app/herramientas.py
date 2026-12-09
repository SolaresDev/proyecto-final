import csv
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DATOS = RAIZ / "data"


def _cargar_csv(nombre):
    with (DATOS / nombre).open(encoding="utf-8", newline="") as archivo:
        return list(csv.DictReader(archivo))


def _numero(texto):
    valor = float(texto)
    if valor.is_integer():
        return int(valor)
    return valor


def catalogo():
    filas = []
    for fila in _cargar_csv("catalogo.csv"):
        filas.append(
            {
                "clave": fila["clave"],
                "nombre": fila["nombre"],
                "unidad": fila["unidad"],
                "precio": _numero(fila["precio"]),
                "existencia": _numero(fila["existencia"]),
            }
        )
    return filas


def obras():
    filas = []
    for fila in _cargar_csv("obras.csv"):
        filas.append(
            {
                "clave": fila["clave"],
                "nombre": fila["nombre"],
                "etapa": fila["etapa"],
                "avance": int(fila["avance"]),
            }
        )
    return filas


def _normalizar(texto):
    texto = (texto or "").lower()
    return (
        texto.replace("á", "a")
        .replace("é", "e")
        .replace("í", "i")
        .replace("ó", "o")
        .replace("ú", "u")
    )


def _palabras(texto):
    return re.findall(r"[a-z0-9]+", _normalizar(texto))


def buscar_material(texto):
    consulta = _normalizar(texto)
    if not consulta.strip():
        return {"ok": False, "error": "Falta el texto a buscar."}
    puntuados = []
    for orden, material in enumerate(catalogo()):
        nombre = _normalizar(material["nombre"])
        if consulta in nombre or material["clave"].lower() in consulta:
            puntos = 100
        else:
            # "varilla" cuenta dentro de "varillas": se busca la palabra del catalogo en la consulta.
            puntos = sum(1 for parte in nombre.split() if len(parte) > 3 and parte in consulta)
        if puntos:
            puntuados.append((-puntos, orden, material))
    # El material que comparte mas palabras con la consulta va primero.
    puntuados.sort(key=lambda fila: (fila[0], fila[1]))
    return {"ok": True, "materiales": [material for _, _, material in puntuados]}


def cotizar(clave, cantidad):
    try:
        piezas = float(cantidad)
    except (TypeError, ValueError):
        return {"ok": False, "error": "La cantidad tiene que ser un numero."}
    if piezas <= 0:
        return {"ok": False, "error": "La cantidad tiene que ser mayor que cero."}
    clave_limpia = str(clave or "").strip().upper()
    for material in catalogo():
        if material["clave"] == clave_limpia:
            total = round(material["precio"] * piezas, 2)
            if float(total).is_integer():
                total = int(total)
            if float(piezas).is_integer():
                piezas = int(piezas)
            return {
                "ok": True,
                "clave": material["clave"],
                "nombre": material["nombre"],
                "unidad": material["unidad"],
                "precio_unitario": material["precio"],
                "cantidad": piezas,
                "total": total,
            }
    return {"ok": False, "error": f"No existe la clave {clave_limpia} en el catalogo."}


# Palabras de los nombres de obra que tambien se usan al hablar ("muestrame", "la obra")
# y que por si solas no identifican una obra.
_GENERICAS = {"casa", "obra", "muestra"}


def _coincide(palabra_obra, palabras_consulta):
    """Palabra completa, aceptando el plural sencillo: pino/pinos, taller/talleres."""
    return any(p in (palabra_obra, palabra_obra + "s", palabra_obra + "es") for p in palabras_consulta)


def estado_obra(texto):
    palabras = _palabras(texto)
    if not palabras:
        return {"ok": False, "error": "Falta el nombre de la obra."}
    consulta = " ".join(palabras)
    puntuadas = []
    for obra in obras():
        nombre = " ".join(_palabras(obra["nombre"]))
        if nombre in consulta or obra["clave"].lower() in consulta:
            return {"ok": True, "obra": obra}
        puntos = sum(
            1
            for parte in nombre.split()
            if len(parte) > 4 and parte not in _GENERICAS and _coincide(parte, palabras)
        )
        if puntos:
            puntuadas.append((puntos, obra))
    if not puntuadas:
        return {"ok": False, "error": "No hay una obra con ese nombre en el registro."}
    puntuadas.sort(key=lambda fila: -fila[0])
    if len(puntuadas) > 1 and puntuadas[0][0] == puntuadas[1][0]:
        return {
            "ok": False,
            "error": "Hay varias obras posibles; pide el nombre completo.",
            "opciones": [obra["nombre"] for puntos, obra in puntuadas if puntos == puntuadas[0][0]],
        }
    return {"ok": True, "obra": puntuadas[0][1]}


def consultar_manual(texto):
    consulta = _normalizar(texto)
    palabras = [p for p in re.findall(r"[a-z0-9]+", consulta) if len(p) > 3]
    if not palabras:
        return {"ok": False, "error": "La consulta es demasiado corta."}
    manual = (DATOS / "manual.md").read_text(encoding="utf-8")
    mejor = None
    mejor_puntos = 0
    for bloque in re.split(r"\n\s*\n", manual):
        lineas = [linea.strip() for linea in bloque.splitlines() if linea.strip() and not linea.strip().startswith("#")]
        limpio = " ".join(lineas)
        if not limpio:
            continue
        puntos = sum(1 for palabra in palabras if palabra in _normalizar(limpio))
        if puntos > mejor_puntos:
            mejor = limpio
            mejor_puntos = puntos
    if not mejor:
        return {"ok": False, "error": "Eso no consta en el manual interno."}
    return {"ok": True, "fragmento": mejor}


HERRAMIENTAS = {
    "buscar_material": buscar_material,
    "cotizar": cotizar,
    "estado_obra": estado_obra,
    "consultar_manual": consultar_manual,
}


def ejecutar(nombre, argumentos):
    funcion = HERRAMIENTAS.get(nombre)
    if funcion is None:
        return {"ok": False, "error": f"Herramienta desconocida: {nombre}"}
    if not isinstance(argumentos, dict):
        return {"ok": False, "error": "Los argumentos tienen que ser un objeto."}
    try:
        return funcion(**argumentos)
    except TypeError:
        return {"ok": False, "error": "Argumentos invalidos para la herramienta."}
