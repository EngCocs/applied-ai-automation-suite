"""
Doctor Byte - Servicio de Integración con Prolog
Interfaz entre Flask y el motor de inferencia SWI-Prolog via pyswip
"""

import os
from pyswip import Prolog, Atom, Variable, Functor, call

# ------------------------------------------------------------
#  Configuración y carga del motor Prolog
# ------------------------------------------------------------

_BASE_DIR = os.path.dirname(os.path.abspath(__file__))
_KB_PATH = os.path.join(_BASE_DIR, '..', 'knowledge_base', 'doctor_byte.pl')
_KB_PATH = os.path.normpath(_KB_PATH)

_prolog = Prolog()

try:
    _prolog.consult(_KB_PATH)
except Exception as e:
    raise RuntimeError(
        f"[Doctor Byte] No se pudo cargar la base de conocimiento: {_KB_PATH}\nError: {e}"
    )

# ------------------------------------------------------------
#  Helper privado: decodificar salida de pyswip
# ------------------------------------------------------------

def _decodificar(valor):
    """
    Convierte la salida de pyswip a string Python limpio.
    Maneja: bytes, Atom de SWI, str y tipos primitivos.
    """
    if isinstance(valor, bytes):
        return valor.decode('utf-8', errors='replace').strip()

    if isinstance(valor, Atom):
        raw = str(valor)
        return raw.strip()

    if isinstance(valor, str):
        return valor.strip()

    if isinstance(valor, (int, float)):
        return str(valor)

    # Fallback: intentar conversión directa
    try:
        raw = str(valor)
        return raw.strip()
    except Exception:
        return ''


def _limpiar_string(texto):
    """
    Elimina comillas simples sobrantes que SWI-Prolog agrega
    en atoms con espacios o caracteres especiales.
    """
    if not texto:
        return texto
    if texto.startswith("'") and texto.endswith("'"):
        return texto[1:-1]
    return texto


def _decodificar_completo(valor):
    """Pipeline completo: decodifica y limpia el valor."""
    return _limpiar_string(_decodificar(valor))


# ------------------------------------------------------------
#  Helper privado: formatear lista Python -> lista Prolog
# ------------------------------------------------------------

def _lista_a_prolog(lista_sintomas):
    """
    Convierte una lista de strings Python a sintaxis de lista Prolog.

    Ejemplo:
        ['pantalla_azul', 'se_apaga_solo']
        -> '[pantalla_azul,se_apaga_solo]'
    """
    if not lista_sintomas:
        return '[]'

    items_limpios = []
    for s in lista_sintomas:
        # Normaliza: minúsculas, espacios a guiones bajos
        item = str(s).strip().lower().replace(' ', '_')
        items_limpios.append(item)

    return '[' + ','.join(items_limpios) + ']'


# ------------------------------------------------------------
#  Función principal pública
# ------------------------------------------------------------

def obtener_diagnostico(lista_sintomas):
    """
    Consulta el motor Prolog con los síntomas del usuario y retorna
    el diagnóstico más probable.

    Args:
        lista_sintomas (list[str]): Lista de síntomas en formato string.
            Ejemplo: ['pantalla_azul', 'se_apaga_solo', 'reinicios_inesperados']

    Returns:
        dict | None:
            En caso de éxito:
                {
                    "falla": str,           # Identificador de la falla
                    "recomendacion": str    # Texto de recomendación
                }
            En caso de error o sin resultados: None
    """
    if not lista_sintomas or not isinstance(lista_sintomas, list):
        return None

    try:
        sintomas_prolog = _lista_a_prolog(lista_sintomas)
        query_str = f"diagnosticar({sintomas_prolog}, Falla, Recomendacion)"

        resultados = list(_prolog.query(query_str, maxresult=1))

        if not resultados:
            return None

        primer_resultado = resultados[0]

        falla_raw = primer_resultado.get('Falla', None)
        recomendacion_raw = primer_resultado.get('Recomendacion', None)

        if falla_raw is None or recomendacion_raw is None:
            return None

        falla = _decodificar_completo(falla_raw)
        recomendacion = _decodificar_completo(recomendacion_raw)

        if not falla:
            return None

        return {
            "falla": falla,
            "recomendacion": recomendacion
        }

    except Exception as e:
        print(f"[Doctor Byte] Error durante el diagnóstico: {e}")
        return None


# ------------------------------------------------------------
#  Función auxiliar: obtener todos los diagnósticos posibles
# ------------------------------------------------------------

def obtener_todos_diagnosticos(lista_sintomas):
    """
    Retorna todos los diagnósticos posibles para el conjunto de síntomas,
    ordenados por relevancia (mayor número de coincidencias primero).

    Args:
        lista_sintomas (list[str]): Lista de síntomas en formato string.

    Returns:
        list[dict] | None:
            Lista de diagnósticos en formato:
                [
                    {"falla": str, "recomendacion": str},
                    ...
                ]
            None si ocurre un error.
    """
    if not lista_sintomas or not isinstance(lista_sintomas, list):
        return None

    try:
        sintomas_prolog = _lista_a_prolog(lista_sintomas)
        query_str = f"todos_diagnosticos({sintomas_prolog}, Resultados)"

        resultados = list(_prolog.query(query_str, maxresult=1))

        if not resultados:
            return []

        resultados_prolog = resultados[0].get('Resultados', [])

        diagnosticos = []
        for item in resultados_prolog:
            # Cada item es un par Falla-Recomendacion (functor '-'/2 en Prolog)
            if hasattr(item, 'args') and len(item.args) == 2:
                falla = _decodificar_completo(item.args[0])
                recomendacion = _decodificar_completo(item.args[1])
                if falla:
                    diagnosticos.append({
                        "falla": falla,
                        "recomendacion": recomendacion
                    })

        return diagnosticos if diagnosticos else []

    except Exception as e:
        print(f"[Doctor Byte] Error al obtener todos los diagnósticos: {e}")
        return None


# ------------------------------------------------------------
#  Función auxiliar: listar síntomas conocidos
# ------------------------------------------------------------

def obtener_sintomas_conocidos():
    """
    Retorna la lista completa de síntomas registrados en la base de conocimiento.

    Returns:
        list[str]: Lista de síntomas disponibles.
        None si ocurre un error.
    """
    try:
        resultados = list(_prolog.query("sintoma(S)"))
        return [_decodificar_completo(r['S']) for r in resultados]
    except Exception as e:
        print(f"[Doctor Byte] Error al obtener síntomas: {e}")
        return None


# ------------------------------------------------------------
#  Función auxiliar: listar fallas conocidas
# ------------------------------------------------------------

def obtener_fallas_conocidas():
    """
    Retorna la lista completa de fallas registradas en la base de conocimiento.

    Returns:
        list[str]: Lista de fallas diagnosticables.
        None si ocurre un error.
    """
    try:
        resultados = list(_prolog.query("falla(Nombre, _)"))
        return [_decodificar_completo(r['Nombre']) for r in resultados]
    except Exception as e:
        print(f"[Doctor Byte] Error al obtener fallas: {e}")
        return None
