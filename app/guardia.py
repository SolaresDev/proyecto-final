import json
import re
from decimal import Decimal, InvalidOperation

# Primero intenta un numero con comas de miles bien formadas (4,300 o 1,234,567.50);
# si no, un entero o un decimal con punto (215, 14.5).
_NUMERO = re.compile(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?")


def _normalizar(token):
    """Escribe cada cifra de una sola forma: 4,300.00 -> 4300, 14.50 -> 14.5, 05 -> 5."""
    texto = token.replace(",", "")
    try:
        valor = Decimal(texto)
    except InvalidOperation:
        return texto
    if valor == valor.to_integral_value():
        return str(int(valor))
    return format(valor.normalize(), "f")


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
