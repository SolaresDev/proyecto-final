import json
from pathlib import Path

from app.guardia import cifras_sin_respaldo
from app.herramientas import ejecutar
from app.memoria import agregar, recortar

RAIZ = Path(__file__).resolve().parents[1]
MAX_HERRAMIENTAS = 4
MAX_MENSAJES = 8


def cargar_sistema():
    return (RAIZ / "prompts" / "sistema.md").read_text(encoding="utf-8")


class Agente:
    def __init__(self, llamar, declaraciones):
        self.llamar = llamar
        self.declaraciones = declaraciones
        self.sistema = cargar_sistema()
        self.historial = []

    def reset(self):
        self.historial = []

    def _salida(self, pregunta, respuesta, sueltas, entregable, resultados, traza, error=None):
        salida = {
            "pregunta": pregunta,
            "respuesta": respuesta,
            "cifras_sin_respaldo": sueltas,
            "entregable": entregable,
            "resultados": resultados,
            "traza": traza,
        }
        if error:
            salida["error"] = error
        return salida

    def responder(self, pregunta):
        antes = len(self.historial)
        agregar(self.historial, {"rol": "usuario", "texto": pregunta})
        resultados = []
        traza = []
        usadas = 0
        while True:
            visible = recortar(self.historial, MAX_MENSAJES)
            try:
                salida = self.llamar(visible, self.sistema, self.declaraciones)
            except Exception as exc:  # cuota, red, clave invalida: el chat no se cae
                # Se quita la pregunta a medias para que la memoria no quede inconsistente.
                del self.historial[antes:]
                detalle = f"{type(exc).__name__}: {str(exc)[:200]}"
                return self._salida(
                    pregunta,
                    "Respuesta: No pude consultar el modelo en este momento. Intenta de nuevo.",
                    [],
                    False,
                    resultados,
                    traza,
                    error=detalle,
                )
            traza.append(salida)
            if salida["tipo"] == "texto":
                texto = salida["texto"]
                agregar(self.historial, {"rol": "modelo", "texto": texto})
                sueltas = cifras_sin_respaldo(texto, pregunta, resultados)
                mostrado = texto
                if sueltas:
                    mostrado += (
                        "\n[Aviso] Estas cifras no salen de una herramienta: "
                        + ", ".join(sueltas)
                    )
                return self._salida(pregunta, mostrado, sueltas, not sueltas, resultados, traza)
            if usadas >= MAX_HERRAMIENTAS:
                break
            nombre = salida["nombre"]
            argumentos = salida.get("argumentos") or {}
            resultado = ejecutar(nombre, argumentos)
            usadas += 1
            resultados.append({"herramienta": nombre, "argumentos": argumentos, "resultado": resultado})
            agregar(
                self.historial,
                {"rol": "modelo", "texto": "", "llamada": {"nombre": nombre, "argumentos": argumentos}},
            )
            agregar(
                self.historial,
                {"rol": "herramienta", "nombre": nombre, "resultado": resultado, "texto": json.dumps(resultado, ensure_ascii=False)},
            )
        cierre = "Respuesta: No alcance a cerrar la consulta dentro del limite de herramientas."
        agregar(self.historial, {"rol": "modelo", "texto": cierre})
        return self._salida(pregunta, cierre, [], False, resultados, traza)
