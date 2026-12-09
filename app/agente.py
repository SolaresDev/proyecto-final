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

    def responder(self, pregunta):
        agregar(self.historial, {"rol": "usuario", "texto": pregunta})
        resultados = []
        traza = []
        for _ in range(MAX_HERRAMIENTAS + 1):
            visible = recortar(self.historial, MAX_MENSAJES)
            salida = self.llamar(visible, self.sistema, self.declaraciones)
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
                return {
                    "pregunta": pregunta,
                    "respuesta": mostrado,
                    "cifras_sin_respaldo": sueltas,
                    "entregable": not sueltas,
                    "resultados": resultados,
                    "traza": traza,
                }
            nombre = salida["nombre"]
            argumentos = salida.get("argumentos") or {}
            resultado = ejecutar(nombre, argumentos)
            resultados.append({"herramienta": nombre, "argumentos": argumentos, "resultado": resultado})
            agregar(
                self.historial,
                {"rol": "modelo", "texto": "", "llamada": {"nombre": nombre, "argumentos": argumentos}},
            )
            agregar(
                self.historial,
                {"rol": "herramienta", "nombre": nombre, "resultado": resultado, "texto": json.dumps(resultado, ensure_ascii=False)},
            )
        return {
            "pregunta": pregunta,
            "respuesta": "Respuesta: No alcance a cerrar la consulta dentro del limite de herramientas.",
            "cifras_sin_respaldo": [],
            "entregable": False,
            "resultados": resultados,
            "traza": traza,
        }
