
import os
from pyswip import Prolog


#------ Instancia global de Prolog ---------------------------------------------
prolog = Prolog()


_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PROLOG_FILE = os.path.join(_BASE_DIR, "rutas.pl")


if not os.path.isfile(_PROLOG_FILE):
    raise FileNotFoundError(f"No se encontró el archivo Prolog: {_PROLOG_FILE}")

print(f"[prolog_service] Cargando base de conocimiento: {_PROLOG_FILE}")

# Limpiar cualquier cache previo para evitar duplicados al recargar con debug=True
prolog.retractall("distancia(_,_,_)")
prolog.retractall("conectado(_,_,_)")
prolog.retractall("buscar_ruta(_,_,_,_,_)")
prolog.retractall("ruta_mas_corta(_,_,_,_)")
prolog.retractall("todas_las_rutas(_,_,_)")


prolog.consult(_PROLOG_FILE)
print("[prolog_service] Base de conocimiento cargada exitosamente.")



def _decodificar(valor):
    # pyswip puede devolver valores como bytes, Atom o strings.
    
    if isinstance(valor, bytes):
        return valor.decode("utf-8")
    if isinstance(valor, list):
        return [_decodificar(v) for v in valor]
    return str(valor)


def _decodificar_ruta(ruta_prolog):
    
    if isinstance(ruta_prolog, list):
        return [_decodificar(nodo) for nodo in ruta_prolog]
    return _decodificar(ruta_prolog)


# -----Servicios publicos ----------------------------------------
def obtener_ruta_mas_corta(origen, destino):
    
    todas = obtener_todas_las_rutas(origen, destino)
    
    if not todas:
        return None
        
    return todas[0]  

def obtener_todas_las_rutas(origen, destino):
    
    consulta = f"todas_las_rutas('{origen}', '{destino}', ListaRutas)"
    print(f"[DEBUG] Consulta todas_las_rutas: {consulta}")

    resultados = list(prolog.query(consulta))
    print(f"[DEBUG] Resultados todas_las_rutas: {resultados}")

    if not resultados:
        return []

    lista_cruda = resultados[0]["ListaRutas"]

    rutas_formateadas = []
    for par in lista_cruda:
        # par es una lista [Distancia, Ruta] según el formato del .pl actual
        distancia = int(_decodificar(par[0]))
        ruta = _decodificar_ruta(list(par[1]))
        rutas_formateadas.append({
            "ruta": ruta,
            "distancia": distancia
        })

    return rutas_formateadas


def agregar_conexion(origen, destino, kilometros):
    
    hecho_ida = f"distancia('{origen}', '{destino}', {kilometros})"
    hecho_vuelta = f"distancia('{destino}', '{origen}', {kilometros})"

    print(f"[DEBUG] assertz: {hecho_ida}")
    print(f"[DEBUG] assertz: {hecho_vuelta}")

    prolog.assertz(hecho_ida)
    prolog.assertz(hecho_vuelta)

    #  Escribir fisicamente al final del archivo rutas.pl
    with open(_PROLOG_FILE, "a", encoding="utf-8") as archivo:
        archivo.write(f"\n% Conexión dinámica: {origen} <-> {destino}\n")
        archivo.write(f"{hecho_ida}.\n")
        archivo.write(f"{hecho_vuelta}.\n")

    return {
        "mensaje": f"Conexión agregada: {origen} <-> {destino} ({kilometros} km)",
        "hechos_agregados": [hecho_ida, hecho_vuelta]
    }