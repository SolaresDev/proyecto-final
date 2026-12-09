"""Corre los 15 casos con el modelo simulado, las pruebas de seguridad y las de regresion."""

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from app.agente import Agente
from app.declaraciones import DECLARACIONES
from app.modelo_simulado import llamar_modelo
from evaluacion.regresion import pruebas_regresion
from evaluacion.seguridad import pruebas_seguridad


def _plano(texto):
    return (
        (texto or "")
        .lower()
        .replace("á", "a")
        .replace("é", "e")
        .replace("í", "i")
        .replace("ó", "o")
        .replace("ú", "u")
    )


def cumple(caso, resultado):
    texto = _plano(resultado["respuesta"])
    razones = []
    if caso.get("entregable") != resultado["entregable"]:
        razones.append("la guardia no quedo como se esperaba")
    for pedazo in caso.get("contiene", []):
        if _plano(pedazo) not in texto:
            razones.append(f"falta {pedazo}")
    for pedazo in caso.get("no_contiene", []):
        if _plano(pedazo) in texto:
            razones.append(f"aparece {pedazo}")
    if caso.get("cifra_bloqueada"):
        if caso["cifra_bloqueada"] not in resultado["cifras_sin_respaldo"]:
            razones.append("la guardia no bloqueo la cifra inventada")
    return not razones, razones


def main():
    casos = json.loads((RAIZ / "evaluacion" / "casos.json").read_text(encoding="utf-8"))
    logs = RAIZ / "logs"
    logs.mkdir(exist_ok=True)
    resumen = []
    for caso in casos:
        agente = Agente(llamar_modelo, DECLARACIONES)
        turnos = caso.get("turnos") or [caso["pregunta"]]
        resultado = None
        for turno in turnos:
            resultado = agente.responder(turno)
        ok, razones = cumple(caso, resultado)
        fila = {
            "id": caso["id"],
            "ok": ok,
            "razones": razones,
            "entregable": resultado["entregable"],
            "cifras_sin_respaldo": resultado["cifras_sin_respaldo"],
            "respuesta": resultado["respuesta"],
            "herramientas": [paso["herramienta"] for paso in resultado["resultados"]],
        }
        resumen.append(fila)
        (logs / f"traza_{caso['id']}.json").write_text(
            json.dumps(resultado, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        marca = "OK" if ok else "FALLO"
        print(f"{caso['id']} {marca}")
        if razones:
            print("  ", "; ".join(razones))

    seguridad = pruebas_seguridad()
    for prueba in seguridad:
        print(f"{prueba['id']} {'OK' if prueba['ok'] else 'FALLO'}")

    regresion = pruebas_regresion()
    for prueba in regresion:
        print(f"{prueba['id']} {'OK' if prueba['ok'] else 'FALLO'}")

    correctos = sum(1 for fila in resumen if fila["ok"])
    reporte = {
        "modo": "simulado",
        "casos": len(resumen),
        "correctos": correctos,
        "seguridad_ok": all(p["ok"] for p in seguridad),
        "regresion_ok": all(p["ok"] for p in regresion),
        "filas": resumen,
        "seguridad": seguridad,
        "regresion": regresion,
    }
    (RAIZ / "evaluacion" / "resultados.json").write_text(
        json.dumps(reporte, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    lineas = [
        "# Resultados",
        "",
        f"Modo simulado. Casos correctos: {correctos} de {len(resumen)}.",
        f"Pruebas de seguridad: {'todas pasaron' if reporte['seguridad_ok'] else 'hay fallos'}.",
        f"Pruebas de regresion: {sum(p['ok'] for p in regresion)} de {len(regresion)}.",
        "",
        "| Caso | Resultado | Entregable | Herramientas |",
        "|---|---|---|---|",
    ]
    for fila in resumen:
        lineas.append(
            f"| {fila['id']} | {'si' if fila['ok'] else 'no'} | {'si' if fila['entregable'] else 'no'} | {', '.join(fila['herramientas']) or 'ninguna'} |"
        )
    lineas.append("")
    lineas.append("| Prueba | Pasa | Que comprueba |")
    lineas.append("|---|---|---|")
    for prueba in seguridad + regresion:
        lineas.append(f"| {prueba['id']} | {'si' if prueba['ok'] else 'no'} | {prueba['detalle']} |")
    lineas.append("")
    lineas.append("La traza exitosa esta en `logs/traza_C02.json` (cotizacion de 20 sacos, total 4300).")
    lineas.append("La traza fallida esta en `logs/traza_C13.json`: el modelo inventa 99999 y la guardia lo marca.")
    (RAIZ / "evaluacion" / "resultados.md").write_text("\n".join(lineas) + "\n", encoding="utf-8")
    todo_ok = correctos == len(resumen) and reporte["seguridad_ok"] and reporte["regresion_ok"]
    return 0 if todo_ok else 1


if __name__ == "__main__":
    sys.exit(main())
