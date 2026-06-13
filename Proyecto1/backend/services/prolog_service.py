
import os
from pyswip import Prolog, Atom, Variable, Functor, call

#  Configuración y carga del motor Prolog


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


# decodificar salida de pyswip


def _decodificar(valor):
    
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
   
    if not texto:
        return texto
    if texto.startswith("'") and texto.endswith("'"):
        return texto[1:-1]
    return texto


def _decodificar_completo(valor):
    """Pipeline completo: decodifica y limpia el valor."""
    return _limpiar_string(_decodificar(valor))



#  formatear lista Python -> lista Prolog


def _lista_a_prolog(lista_sintomas):
    
    if not lista_sintomas:
        return '[]'

    items_limpios = []
    for s in lista_sintomas:
        # Normaliza: minúsculas, espacios a guiones bajos
        item = str(s).strip().lower().replace(' ', '_')
        items_limpios.append(item)

    return '[' + ','.join(items_limpios) + ']'



#  Función principal pública


def obtener_diagnostico(lista_sintomas):
    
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



#  obtener todos los diagnósticos posibles


def obtener_todos_diagnosticos(lista_sintomas):
    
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



#   listar síntomas conocidos


def obtener_sintomas_conocidos():
    
    try:
        resultados = list(_prolog.query("sintoma(S)"))
        return [_decodificar_completo(r['S']) for r in resultados]
    except Exception as e:
        print(f"[Doctor Byte] Error al obtener síntomas: {e}")
        return None



#  listar fallas conocidas


def obtener_fallas_conocidas():
    
    try:
        resultados = list(_prolog.query("falla(Nombre, _)"))
        return [_decodificar_completo(r['Nombre']) for r in resultados]
    except Exception as e:
        print(f"[Doctor Byte] Error al obtener fallas: {e}")
        return None



#  Funciones de modificación (CRUD Base de Conocimiento)


def agregar_sintoma(nuevo_sintoma):
   
    sintoma_limpio = str(nuevo_sintoma).strip().lower().replace(' ', '_')
    try:
        _prolog.assertz(f"sintoma({sintoma_limpio})")
        with open(_KB_PATH, 'a', encoding='utf-8') as f:
            f.write(f"\nsintoma({sintoma_limpio}).\n")
        return {"success": True, "message": f"Síntoma '{sintoma_limpio}' agregado correctamente"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def agregar_falla(nombre_falla, lista_sintomas, texto_recomendacion):
    
    falla_limpia = str(nombre_falla).strip().lower().replace(' ', '_')
    sintomas_prolog = _lista_a_prolog(lista_sintomas)
    
    # Escapar comillas simples en el texto de recomendación para Prolog
    recomendacion_escapada = str(texto_recomendacion).replace("'", "''")
    
    try:
        _prolog.assertz(f"falla({falla_limpia}, {sintomas_prolog})")
        _prolog.assertz(f"recomendacion({falla_limpia}, '{recomendacion_escapada}')")
        
        with open(_KB_PATH, 'a', encoding='utf-8') as f:
            f.write(f"\nfalla({falla_limpia}, {sintomas_prolog}).\n")
            f.write(f"recomendacion({falla_limpia}, '{recomendacion_escapada}').\n")
            
        return {"success": True, "message": f"Falla '{falla_limpia}' agregada correctamente"}
    except Exception as e:
        return {"success": False, "error": str(e)}

def eliminar_sintoma_kb(sintoma_nombre):
    """Elimina un síntoma de la memoria de Prolog y del archivo físico .pl"""
    sintoma_limpio = str(sintoma_nombre).strip().lower().replace(' ', '_')
    try:
        _prolog.retractall(f"sintoma({sintoma_limpio})")
        
        with open(_KB_PATH, 'r', encoding='utf-8') as f:
            lineas = f.readlines()
            
        nuevas_lineas = [l for l in lineas if not l.strip().startswith(f"sintoma({sintoma_limpio}).")]
        
        with open(_KB_PATH, 'w', encoding='utf-8') as f:
            f.writelines(nuevas_lineas)
            
        return {"success": True, "message": f"Síntoma '{sintoma_limpio}' eliminado correctamente"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def eliminar_falla_kb(falla_nombre):
    """Elimina una falla y su recomendación de la memoria de Prolog y del archivo físico .pl"""
    falla_limpia = str(falla_nombre).strip().lower().replace(' ', '_')
    try:
        _prolog.retractall(f"falla({falla_limpia}, _)")
        _prolog.retractall(f"recomendacion({falla_limpia}, _)")
        
        with open(_KB_PATH, 'r', encoding='utf-8') as f:
            lineas = f.readlines()
            
        nuevas_lineas = [
            l for l in lineas 
            if not l.strip().startswith(f"falla({falla_limpia},") 
            and not l.strip().startswith(f"recomendacion({falla_limpia},")
        ]
        
        with open(_KB_PATH, 'w', encoding='utf-8') as f:
            f.writelines(nuevas_lineas)
            
        return {"success": True, "message": f"Falla '{falla_limpia}' eliminada correctamente"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def editar_falla_kb(nombre_viejo, nombre_nuevo, nuevos_sintomas, nueva_recomendacion):
    """Edita una falla eliminando su registro anterior y añadiendo el actualizado (Soporta renombre)"""
    res_eliminar = eliminar_falla_kb(nombre_viejo)
    if not res_eliminar["success"]:
        return res_eliminar
    return agregar_falla(nombre_nuevo, nuevos_sintomas, nueva_recomendacion)

def obtener_todas_fallas_completas():
    """Retorna lista de diccionarios con falla, síntomas y recomendación para el frontend."""
    try:
        fallas_raw = list(_prolog.query("falla(Nombre, Sintomas)"))
        resultados = []
        for f in fallas_raw:
            nombre = _decodificar_completo(f['Nombre'])
            
            # Decodificar lista de síntomas
            sintomas_list = f['Sintomas']
            sintomas = [_decodificar_completo(s) for s in sintomas_list] if isinstance(sintomas_list, list) else []
            
            # Obtener recomendación asociada
            recom_raw = list(_prolog.query(f"recomendacion({nombre}, R)"))
            recomendacion = _decodificar_completo(recom_raw[0]['R']) if recom_raw else ""
            
            resultados.append({
                "falla": nombre,
                "sintomas": sintomas,
                "recomendacion": recomendacion
            })
        return resultados
    except Exception as e:
        print(f"[Doctor Byte] Error al obtener fallas completas: {e}")
        return None

def editar_sintoma_kb(viejo_nombre, nuevo_nombre):
    """Edita el síntoma y actualiza en cascada todas las fallas que lo contenían."""
    viejo_limpio = str(viejo_nombre).strip().lower().replace(' ', '_')
    nuevo_limpio = str(nuevo_nombre).strip().lower().replace(' ', '_')
    try:
        # Actualizar el síntoma en memoria
        _prolog.retractall(f"sintoma({viejo_limpio})")
        _prolog.assertz(f"sintoma({nuevo_limpio})")
        
        #  Actualizar la línea del síntoma en el archivo .pl
        with open(_KB_PATH, 'r', encoding='utf-8') as f:
            lineas = f.readlines()
            
        nuevas_lineas = []
        for l in lineas:
            if l.strip() == f"sintoma({viejo_limpio}).":
                nuevas_lineas.append(f"sintoma({nuevo_limpio}).\n")
            else:
                nuevas_lineas.append(l)
                
        with open(_KB_PATH, 'w', encoding='utf-8') as f:
            f.writelines(nuevas_lineas)
            
        
        fallas = obtener_todas_fallas_completas()
        for f in fallas:
            if viejo_limpio in f['sintomas']:
                # Reemplazar el síntoma viejo por el nuevo en la lista
                sintomas_actualizados = [nuevo_limpio if s == viejo_limpio else s for s in f['sintomas']]
                # Guardar la falla con su nueva lista de síntomas
                editar_falla_kb(f['falla'], f['falla'], sintomas_actualizados, f['recomendacion'])
                
        return {"success": True, "message": f"Síntoma actualizado a '{nuevo_limpio}'"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def obtener_reglas_usuario():
    """Retorna la lista de todas las reglas de usuario registradas en Prolog."""
    try:
        reglas_raw = list(_prolog.query("regla_usuario(Nombre, Sintomas, Rec)"))
        resultados = []
        for r in reglas_raw:
            nombre = _decodificar_completo(r['Nombre'])
            if nombre == 'dummy_regla':
                continue
            sintomas_list = r['Sintomas']
            sintomas = [_decodificar_completo(s) for s in sintomas_list] if isinstance(sintomas_list, list) else []
            recom = _decodificar_completo(r['Rec'])
            resultados.append({
                "nombre": nombre,
                "sintomas": sintomas,
                "recomendacion": recom
            })
        return resultados
    except Exception as e:
        print(f"[Doctor Byte] Error al obtener reglas de usuario: {e}")
        return None


def agregar_regla_kb(nombre, lista_sintomas, texto_recomendacion):
    """Agrega una regla de usuario a la memoria de Prolog y al archivo físico."""
    nombre_limpio = str(nombre).strip().lower().replace(' ', '_')
    sintomas_prolog = _lista_a_prolog(lista_sintomas)
    recom_escapada = str(texto_recomendacion).replace("'", "''")
    try:
        _prolog.assertz(f"regla_usuario({nombre_limpio}, {sintomas_prolog}, '{recom_escapada}')")
        with open(_KB_PATH, 'a', encoding='utf-8') as f:
            f.write(f"\nregla_usuario({nombre_limpio}, {sintomas_prolog}, '{recom_escapada}').\n")
        return {"success": True, "message": f"Regla '{nombre_limpio}' agregada correctamente"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def eliminar_regla_kb(nombre):
    """Elimina una regla de usuario de la memoria de Prolog y del archivo físico."""
    nombre_limpio = str(nombre).strip().lower().replace(' ', '_')
    try:
        _prolog.retractall(f"regla_usuario({nombre_limpio}, _, _)")
        
        with open(_KB_PATH, 'r', encoding='utf-8') as f:
            lineas = f.readlines()
            
        nuevas_lineas = [
            l for l in lineas 
            if not l.strip().startswith(f"regla_usuario({nombre_limpio},")
        ]
        
        with open(_KB_PATH, 'w', encoding='utf-8') as f:
            f.writelines(nuevas_lineas)
            
        return {"success": True, "message": f"Regla '{nombre_limpio}' eliminada correctamente"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def editar_regla_kb(nombre, nuevos_sintomas, nueva_recomendacion):
    """Edita una regla de usuario eliminando el registro viejo y agregando el nuevo."""
    res_eliminar = eliminar_regla_kb(nombre)
    if not res_eliminar["success"]:
        return res_eliminar
    return agregar_regla_kb(nombre, nuevos_sintomas, nueva_recomendacion)

