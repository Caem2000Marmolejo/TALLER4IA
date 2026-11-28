"""Punto 5. Inferencia mediante encadenamiento hacia adelante."""
from models.logic import match_premises, substitute


def forward_chain(kb):
    """Retorna una tupla con los hechos originales y derivados, sin duplicados.

    Cada ronda usa los hechos disponibles al comenzarla. La base de entrada
    debe conservarse.
    kb.facts contiene objetos Atom; kb.rules contiene objetos Rule con los
    atributos premises y conclusion. Los hechos se comparan directamente.

    Tips:
    - match_premises(regla.premises, hechos) genera (sustitución, hechos usados).
      Si no hay coincidencias, no genera resultados. La sustitución es un
      diccionario, por ejemplo {'?p': 'ana'}.
    - substitute(regla.conclusion, sustitución) retorna un nuevo objeto Atom
      con las variables reemplazadas por los valores de la sustitución.
    """
    conocidos = []
    for hecho in kb.facts:
        if hecho not in conocidos:
            conocidos.append(hecho)

    hubo_cambio = True
    while hubo_cambio:
        hubo_cambio = False
        base = tuple(conocidos)
        nuevos = []
        for regla in kb.rules:
            for sustitucion, usados in match_premises(regla.premises, base):
                derivado = substitute(regla.conclusion, sustitucion)
                if derivado not in conocidos and derivado not in nuevos:
                    nuevos.append(derivado)
        if nuevos:
            conocidos.extend(nuevos)
            hubo_cambio = True

    return tuple(conocidos)
    # FIN DEL BLOQUE DEL ESTUDIANTE
