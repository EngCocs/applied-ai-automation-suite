# Diccionario en memoria con la estructura de 5 laberintos (0: libre, 1: obstáculo)
PREDEFINED_MAZES = {
    1: {
        "name": "Laberinto Clásico",
        "grid": [
            [0, 1, 0, 0, 0],
            [0, 1, 0, 1, 0],
            [0, 0, 0, 1, 0],
            [0, 1, 1, 1, 0],
            [0, 0, 0, 0, 0]
        ],
        "start": {"row": 0, "col": 0},
        "end": {"row": 4, "col": 4}
    },
    2: {
        "name": "El Bloqueo",
        "grid": [
            [0, 0, 0, 0, 0],
            [1, 1, 1, 1, 0],
            [0, 0, 0, 0, 0],
            [0, 1, 1, 1, 1],
            [0, 0, 0, 0, 0]
        ],
        "start": {"row": 0, "col": 0},
        "end": {"row": 4, "col": 4}
    },
    3: {
        "name": "Espiral",
        "grid": [
            [0, 0, 0, 0, 0],
            [1, 1, 1, 1, 0],
            [0, 0, 0, 1, 0],
            [0, 1, 0, 0, 0],
            [0, 1, 1, 1, 1]
        ],
        "start": {"row": 0, "col": 0},
        "end": {"row": 2, "col": 2}
    },
    4: {
        "name": "Cuadrícula Sencilla",
        "grid": [
            [0, 0, 0],
            [0, 1, 0],
            [0, 0, 0]
        ],
        "start": {"row": 0, "col": 0},
        "end": {"row": 2, "col": 2}
    },
    5: {
        "name": "Pasillo Largo",
        "grid": [
            [0, 1, 1, 1, 1],
            [0, 0, 0, 0, 0],
            [1, 1, 1, 1, 0]
        ],
        "start": {"row": 0, "col": 0},
        "end": {"row": 2, "col": 4}
    }
}
