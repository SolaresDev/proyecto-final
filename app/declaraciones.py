DECLARACIONES = [
    {
        "name": "buscar_material",
        "description": "Busca un material en el catalogo de prueba y devuelve clave, precio y existencia.",
        "parameters": {
            "type": "object",
            "properties": {"texto": {"type": "string", "description": "Nombre o clave del material"}},
            "required": ["texto"],
        },
    },
    {
        "name": "cotizar",
        "description": "Calcula el total de una clave del catalogo por la cantidad pedida. No calcules el total tu.",
        "parameters": {
            "type": "object",
            "properties": {
                "clave": {"type": "string"},
                "cantidad": {"type": "number"},
            },
            "required": ["clave", "cantidad"],
        },
    },
    {
        "name": "estado_obra",
        "description": "Devuelve la etapa y el avance de una obra de prueba. No incluye telefonos ni nombres.",
        "parameters": {
            "type": "object",
            "properties": {"texto": {"type": "string", "description": "Nombre de la obra"}},
            "required": ["texto"],
        },
    },
    {
        "name": "consultar_manual",
        "description": "Recupera el fragmento del manual interno que mejor corresponde a la pregunta.",
        "parameters": {
            "type": "object",
            "properties": {"texto": {"type": "string"}},
            "required": ["texto"],
        },
    },
]
