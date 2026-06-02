# Manual Técnico — Sistema de Rutas de Guatemala

## 1. Descripcion General

Este proyecto implementa un sistema híbrido que combina dos tecnologías complementarias para resolver problemas de búsqueda de rutas entre ciudades de Guatemala:

| Componente | Tecnología | Rol |
|---|---|---|
| **Motor de Inferencia** | SWI-Prolog | Define la base de conocimiento (hechos `distancia/3`) y las reglas lógicas de búsqueda (`buscar_ruta/5`, `ruta_mas_corta/4`, `todas_las_rutas/3`). Prolog realiza el razonamiento y la exploración recursiva del grafo. |
| **Backend / API REST** | Python + Flask | Expone los resultados del motor de inferencia como endpoints HTTP consumibles por cualquier cliente (navegador, Postman, frontend web). |
| **Puente de integración** | pyswip | Librería de Python que permite instanciar un intérprete de SWI-Prolog dentro del proceso de Python, cargar archivos `.pl`, ejecutar consultas y recibir resultados directamente en estructuras de datos de Python. |
| **Frontend** | HTML + Tailwind CSS + JavaScript | Interfaz web moderna servida por Flask vía `render_template`, que consume la API con Fetch API. |

El flujo general es:

```
Usuario (Navegador) → Flask (API REST) → pyswip → SWI-Prolog (rutas.pl) → Resultados → JSON → Frontend
```



## 2. Arquitectura

El backend sigue el **Patron de Arquitectura por Capas (Layered Architecture)**, separando las responsabilidades en dos capas principales con un flujo unidireccional de dependencias:

![Captura de búsqueda exitosa](/Practica1/doc/img/image.png)

### 2.1 Capa de Controlador (`controllers/`)

- **Responsabilidad**: Recibir peticiones HTTP, validar datos de entrada y devolver respuestas JSON.
- **No contiene lógica de negocio**. Unicamente delega al servicio.
- Usa **Flask Blueprints** para modularizar las rutas HTTP.
- Archivo principal: `ruta_controller.py` con 2 endpoints:
  - `POST /buscar_rutas` — Recibe `origen` y `destino`, devuelve ruta más corta y todas las rutas.
  - `POST /agregar_conexion` — Recibe `origen`, `destino` y `distancia`, inyecta el hecho en Prolog.

### 2.2 Capa de Servicio (`services/`)

- **Responsabilidad**: Encapsular toda la lógica de comunicación con SWI-Prolog.
- Gestiona la instancia global de `Prolog()`, la carga del archivo `.pl`, la construcción de consultas y la decodificación de resultados.
- Archivo principal: `prolog_service.py` con 3 funciones públicas:
  - `obtener_ruta_mas_corta(origen, destino)` — Devuelve la ruta de menor distancia.
  - `obtener_todas_las_rutas(origen, destino)` — Devuelve todas las rutas ordenadas.
  - `agregar_conexion(origen, destino, km)` — Inyecta un nuevo hecho dinámicamente.

### 2.3 Punto de Entrada (`app.py`)

- Usa el patrón **Application Factory** (`create_app()`) para instanciar Flask.
- Configura CORS (Cross-Origin Resource Sharing) para permitir peticiones desde cualquier origen.
- Registra el Blueprint del controlador.
- Sirve el frontend en `GET /` usando `render_template('index.html')`.



## 3. Estructura del Proyecto

```
Practica1/
│
├── app.py                        # Punto de entrada Flask (factory pattern)
├── requirements.txt              # Dependencias: flask, pyswip, flask-cors
├── rutas.pl                      # Base de conocimiento + reglas Prolog
├── .gitignore                    # Excluye venv/, __pycache__/, .env
│
├── controllers/                  # CAPA DE CONTROLADOR
│   Python
│   └── ruta_controller.py        #    Define los endpoints REST (Blueprint)
├── Doc/                            # DOCUMENTACION
│   └── ManualTecnico.md 
│   └── ManualUsuario.md 
│
├── services/                     # CAPA DE SERVICIO
│   Python
│   └── prolog_service.py         #    Logica de comunicación con SWI-Prolog
│
├── templates/                    # PLANTILLAS HTML (Jinja2)
│   └── index.html                #    Estructura HTML + diseño Tailwind CSS
│
├── static/                       # RCHIVOS ESTATICOS
│   └── js/
│       └── app.js                #    Logica Fetch API + manipulación del DOM
│
└── venv/                         # Entorno virtual de Python (excluido de Git)
```

### ¿Qué hace cada directorio?

| Directorio | Propósito |
|---|---|
| `controllers/` | Recibe las peticiones HTTP, valida los datos de entrada y delega la lógica al servicio. No tiene acceso directo a Prolog. |
| `services/` | Contiene la lógica de negocio y la comunicación directa con el motor de inferencia Prolog vía pyswip. |
| `templates/` | Almacena las plantillas HTML que Flask renderiza con Jinja2. Contiene solo estructura y diseño visual. |
| `static/` | Archivos estáticos servidos directamente por Flask (JavaScript, CSS, imágenes). El JS aquí maneja la interactividad del frontend. |

---

## 4. Integración Python-Prolog

### 4.1 Inicialización y carga

Al importar el módulo `prolog_service.py`, se ejecutan los siguientes pasos en orden:

```python
from pyswip import Prolog

# 1. Crear instancia del intérprete Prolog
prolog = Prolog()

# 2. Calcular la ruta absoluta al archivo .pl
_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PROLOG_FILE = os.path.join(_BASE_DIR, "rutas.pl")

# 3. Limpiar hechos previos (evita duplicados con Flask debug=True)
prolog.retractall("distancia(_,_,_)")

# 4. Cargar la base de conocimiento completa
prolog.consult(_PROLOG_FILE)
```

> **Nota sobre `retractall`**: Flask en modo `debug=True` usa un *reloader* que re-ejecuta el módulo. Sin la limpieza previa, los hechos se duplicarían en cada recarga, causando resultados incorrectos.

### 4.2 Consultas con `prolog.query()`

La función `prolog.query()` ejecuta una consulta Prolog y devuelve un generador de diccionarios Python, donde las claves son los nombres de las variables Prolog:

```python
# Consulta construida con f-string
consulta = f"todas_las_rutas('{origen}', '{destino}', ListaRutas)"

# Ejecutar y materializar resultados
resultados = list(prolog.query(consulta))
# Ejemplo de resultado:
# [{"ListaRutas": [[210, ["guatemala", "coban", "flores"]], ...]}]
```

**Detalle crítico**: Los átomos Prolog (`guatemala`, `flores`) deben enviarse con comillas simples en la cadena de consulta (`'guatemala'`) para evitar que pyswip los interprete como variables (que en Prolog empiezan con mayúscula o son términos no citados que podrían causar ambigüedad).

### 4.3 Decodificación de resultados

pyswip puede devolver valores en distintos formatos (`bytes`, `Atom`, `str`, `int`). El servicio normaliza todo con funciones utilitarias:

```python
def _decodificar(valor):
    if isinstance(valor, bytes):
        return valor.decode("utf-8")   # b'guatemala' → 'guatemala'
    if isinstance(valor, list):
        return [_decodificar(v) for v in valor]
    return str(valor)                  # Atom → string
```

### 4.4 Inyección dinámica con `assertz`

Para agregar nuevas conexiones sin modificar el archivo `.pl` en disco, se usa `prolog.assertz()`, que inserta un hecho al final de la base de conocimiento en memoria:

```python
def agregar_conexion(origen, destino, kilometros):
    # Inyectar ambas direcciones (bidireccional)
    prolog.assertz(f"distancia('{origen}', '{destino}', {kilometros})")
    prolog.assertz(f"distancia('{destino}', '{origen}', {kilometros})")
```

**Comportamiento**: Los hechos inyectados con `assertz` existen únicamente en la sesión actual del intérprete Prolog. Si el servidor Flask se reinicia, se pierden. Solo persisten los hechos escritos en `rutas.pl`.

### 4.5 Diagrama de flujo de una consulta

![Captura de búsqueda exitosa](/Practica1/doc/img/flujo.png)




## 5. Requisitos del Sistema

| Requisito | Versión |
|---|---|
| Python | 3.10+ |
| SWI-Prolog | 8.x o 9.x |
| Flask | 3.1.x |
| pyswip | 0.3.x |
| flask-cors | 6.0.x |
| Navegador | Cualquier navegador moderno con soporte ES6 |

## 6. Mejoras Futuras



### 6.1 Persistencia de conexiones dinámicas



**Problema actual**: Los hechos agregados con `assertz` se pierden al reiniciar el servidor Flask, ya que solo existen en la memoria del intérprete Prolog.



**Solución propuesta**: Implementar una función `guardar_en_disco()` que, al recibir un `POST /agregar_conexion`, tambien escriba el nuevo hecho `distancia/3` al final del archivo `rutas.pl` usando escritura de archivos en Python (`open(..., 'a')`). Esto garantiza que las conexiones agregadas sobrevivan a reinicios del servidor.



### 6.2 Algoritmo de Dijkstra como alternativa al backtracking



**Problema actual**: La búsqueda exhaustiva con `setof + buscar_ruta` explora **todas** las rutas posibles. En un grafo con muchas ciudades y conexiones, esto genera una explosión combinatoria que puede hacer las consultas extremadamente lentas.



**Solución propuesta**: Implementar el algoritmo de Dijkstra en Prolog (usando una cola de prioridad con `assert/retract`) o directamente en Python con la librería `networkx`. El motor Prolog seguiría almacenando el grafo, pero la búsqueda del camino más corto se delegaría a un algoritmo de complejidad O((V+E) log V) en lugar de la exploración exponencial actual.



### 6.3 Visualización del grafo con mapa interactivo



**Problema actual**: El frontend muestra las rutas como texto y tablas, pero no ofrece una representación geográfica visual del grafo de ciudades.



**Solución propuesta**: Integrar la librería JavaScript **Leaflet.js** con un mapa de OpenStreetMap. Cada ciudad tendría coordenadas reales (latitud/longitud almacenadas como hechos adicionales en Prolog: `coordenada(guatemala, 14.6349, -90.5069)`), y la ruta seleccionada se dibujaría como una polilínea sobre el mapa. Esto transformaría la herramienta de una consulta textual a una experiencia geográfica interactiva.



---



### Instalación y ejecución

```bash
# Crear y activar entorno virtual
python3 -m venv venv
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt

# Ejecutar el servidor
python app.py
```

El servidor estará disponible en `http://localhost:5000`.
