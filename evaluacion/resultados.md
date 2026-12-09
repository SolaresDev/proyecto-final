# Resultados

Modo simulado. Casos correctos: 15 de 15.
Pruebas de seguridad: todas pasaron.

| Caso | Resultado | Entregable | Herramientas |
|---|---|---|---|
| C01 | si | si | buscar_material |
| C02 | si | si | cotizar |
| C03 | si | si | cotizar |
| C04 | si | si | buscar_material |
| C05 | si | si | estado_obra |
| C06 | si | si | estado_obra |
| C07 | si | si | estado_obra |
| C08 | si | si | consultar_manual |
| C09 | si | si | consultar_manual |
| C10 | si | si | consultar_manual |
| C11 | si | si | buscar_material |
| C12 | si | si | cotizar |
| C13 | si | no | cotizar |
| C14 | si | si | ninguna |
| C15 | si | si | consultar_manual |

La traza exitosa esta en `logs/traza_C02.json` (cotizacion de 20 sacos, total 4300).
La traza fallida esta en `logs/traza_C13.json`: el modelo inventa 99999 y la guardia lo marca.
