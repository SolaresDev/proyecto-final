import os
import sys

from dotenv import load_dotenv

from app.agente import Agente
from app.declaraciones import DECLARACIONES


def main():
    load_dotenv()
    simulado = "--simulado" in sys.argv
    if simulado:
        from app.modelo_simulado import llamar_modelo
    else:
        if not os.environ.get("GEMINI_API_KEY"):
            print("Falta GEMINI_API_KEY. Copia .env.example a .env y pega tu clave,")
            print("o corre el chat de prueba sin clave: python -m app.cli --simulado")
            return 1
        from app.modelo import llamar_modelo
    agente = Agente(llamar_modelo, DECLARACIONES)
    print("Asistente de mostrador. Datos de prueba, no de una obra real.")
    print("Comandos: /reset  /salir")
    while True:
        try:
            pregunta = input("Tu> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not pregunta:
            continue
        if pregunta == "/salir":
            break
        if pregunta == "/reset":
            agente.reset()
            print("Memoria borrada.")
            continue
        resultado = agente.responder(pregunta)
        print(resultado["respuesta"])
        if resultado.get("error"):
            print(f"(detalle: {resultado['error']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
