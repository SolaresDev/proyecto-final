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
        print(agente.responder(pregunta)["respuesta"])


if __name__ == "__main__":
    main()
