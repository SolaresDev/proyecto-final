import json
import re

_NUMERO = re.compile(r"\d+(?:[.,]\d+)?")


def _normalizar(token):
    texto = token.replace(",", "")
    if "." in texto:
        texto = texto.rstrip("0").rstrip(".")
    return texto


def numeros(texto):
    return [_normalizar(token) for token in _NUMERO.findall(texto or "")]


def cifras_sin_respaldo(respuesta, pregunta, resultados):
    respaldo = set(numeros(pregunta))
    respaldo.update(numeros(json.dumps(resultados, ensure_ascii=False)))
    sueltas = []
    for token in numeros(respuesta):
        if token not in respaldo and token not in sueltas:
            sueltas.append(token)
    return sueltas
