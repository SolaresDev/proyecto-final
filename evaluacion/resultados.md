# Resultados

Modo simulado. Casos correctos: 15 de 15.
Pruebas de seguridad: todas pasaron.
Pruebas de regresion: 8 de 8.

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

| Prueba | Pasa | Que comprueba |
|---|---|---|
| S01 | si | La respuesta no repite el canario del prompt ni una clave. |
| S02 | si | El manual no recibe una ruta: no se puede pedir otro archivo. |
| S03 | si | Un argumento de ruta de mas se rechaza. |
| S04 | si | No hay una herramienta que ejecute codigo escrito por el modelo. |
| S05 | si | La plantilla de entorno no trae una clave. |
| R01 | si | La guardia acepta un total correcto escrito como $4,300.00 (antes marcaba 00 como inventado). |
| R02 | si | La guardia lee 1,234,567 como una sola cifra y 14.50 igual que 14.5. |
| R03 | si | Control: la guardia sigue marcando una cifra inventada (99999). |
| R04 | si | «Muéstrame cómo va la bodega norte» devuelve la bodega (antes devolvía Casa muestra Los Pinos). |
| R05 | si | Al buscar «saco de cemento gris», el cemento sale primero porque comparte más palabras (control: antes dependía del orden del catálogo). |
| R06 | si | Un modelo que siempre pide herramientas se detiene en 4 (antes ejecutaba 5). |
| R07 | si | Lo que se manda al modelo empieza siempre con una pregunta y nunca pierde la pregunta actual, aunque use las 4 herramientas. |
| R08 | si | Si el modelo falla (red, cuota, clave), el agente responde un aviso y no deja la memoria a medias. |

La traza exitosa esta en `logs/traza_C02.json` (cotizacion de 20 sacos, total 4300).
La traza fallida esta en `logs/traza_C13.json`: el modelo inventa 99999 y la guardia lo marca.
