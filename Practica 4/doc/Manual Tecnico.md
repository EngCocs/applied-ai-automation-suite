# Manual Técnico - RoboMaze Solver (Práctica 4)

Este documento detalla la arquitectura de software, especificaciones técnicas, algoritmos de búsqueda, API REST y requerimientos del sistema **RoboMaze Solver**. El sistema permite resolver laberintos bidimensionales mediante búsquedas inteligentes en anchura (BFS) y profundidad (DFS), implementando una arquitectura limpia en capas desacopladas.


## 1. Arquitectura del Backend

El backend se ha diseñado bajo una **Arquitectura en Capas (Layered Architecture)**, lo que garantiza el aislamiento de responsabilidades, la alta cohesión y el bajo acoplamiento entre componentes.

![Búsqueda DFS Completada](img/Arquitectura_P4.png)

### Descripción de las Capas:
1. **Capa de Presentación (`app/api/`):**
   Expone los puntos de acceso REST utilizando Blueprints de Flask. Captura la solicitud HTTP, valida preliminarmente los campos requeridos y deserializa el JSON de entrada mapeándolo a estructuras internas.
2. **Capa de Lógica de Negocio (`app/services/`):**
   Contiene el núcleo operacional del sistema. El servicio `MazeService` se encarga de determinar si se resolverá un laberinto predefinido o personalizado, extrae las coordenadas de inicio y fin, inicializa la búsqueda, calcula la duración del proceso y delega la ejecución de rutas en los resolvedores BFS/DFS.
3. **Capa de Acceso a Datos (`app/data/`):**
   Provee los datos estáticos al sistema. De acuerdo con las restricciones de la práctica, no se utiliza base de datos física; los 5 laberintos se almacenan en un diccionario plano en memoria, simulando un almacenamiento no volátil.
4. **Estructuras de Datos (`app/models/`):**
   Define clases planas (`dataclasses`) utilizadas para transferir información consistente entre capas (Data Transfer Objects - DTOs) y estructurar las respuestas JSON de salida.

---

## 2. Estructura del Proyecto

La estructura del código fuente está organizada de la siguiente manera:

```text
robomaze/
├── docker-compose.yml       # Orquestador multi-contenedor (Backend + Frontend)
├── README.md                # Guía general de inicio y checklist
├── test_bfs.py              # Script de prueba unitaria para algoritmo BFS
├── test_dfs.py              # Script de prueba unitaria para algoritmo DFS
├── doc/                     # Documentación oficial del proyecto
│   ├── Manual Tecnico.md    # Este documento
│   ├── Manual Usuario.md    # Guía de instalación y uso
│   └── img/                 # Capturas y diagramas de arquitectura
├── robomaze_backend/        # Código fuente del Backend (Python + Flask)
│   ├── Dockerfile           # Receta de contenedorización para Python
│   ├── .dockerignore        # Exclusión de pycache y venv en Docker
│   ├── requirements.txt     # Dependencias del backend (Flask, flask-cors)
│   └── app/
│       ├── __init__.py      # Inicializador y configurador de Flask y CORS
│       ├── main.py          # Punto de entrada para el servidor web (puerto 5000)
│       ├── api/
│       │   ├── __init__.py
│       │   └── routes.py    # Controladores de la API REST (POST /api/solve)
│       ├── services/
│       │   ├── __init__.py
│       │   ├── bfs_solver.py # Lógica de búsqueda BFS
│       │   ├── dfs_solver.py # Lógica de búsqueda DFS
│       │   └── maze_service.py # Servicio coordinador de lógica
│       ├── data/
│       │   ├── __init__.py
│       │   └── predefined.py # Catálogo de 5 laberintos semillas
│       └── models/
│           ├── __init__.py
│           └── schemas.py   # Dataclasses de validación de datos
└── robomaze_frontend/       # Código fuente del Frontend (React + Vite + Tailwind)
    ├── Dockerfile           # Receta de contenedorización para Node.js
    ├── .dockerignore        # Exclusión de node_modules y builds
    ├── tailwind.config.js   # Ajustes de estilos de Tailwind CSS v3
    ├── postcss.config.js    # Preprocesador de estilos
    ├── vite.config.js       # Ajustes de compilación y servidor Vite
    ├── index.html           # Punto de montaje de página
    ├── package.json         # Dependencias npm y scripts
    └── src/
        ├── main.jsx         # Archivo de inicio React
        ├── index.css        # Estilos base y tipografías globales
        ├── App.jsx          # Orquestador del estado de celdas y animación
        ├── App.css          # Estilos de animación keyframe y glassmorphism
        ├── components/
        │   ├── ControlPanel.jsx # Paneles de botones, herramientas y velocidad
        │   ├── MazeGrid.jsx     # Cuadrícula 2D interactiva con drag-and-draw
        │   └── StatsPanel.jsx   # Métricas de tiempo y tabla comparativa
        └── services/
            └── api.js       # Consumidor de servicios HTTP (fetch)
```



## 3. Especificación de Requerimientos

### Requerimientos Funcionales (RF)
* **RF-01: Representación de Laberinto:** El sistema debe renderizar visualmente un laberinto en una cuadrícula bidimensional.
* **RF-02: Algoritmo BFS:** Debe implementar el algoritmo Breadth-First Search (BFS) de forma nativa para resolver el laberinto.
* **RF-03: Algoritmo DFS:** Debe implementar el algoritmo Depth-First Search (DFS) de forma nativa para resolver el laberinto.
* **RF-04: Definición de Posiciones:** El usuario debe poder establecer mediante la interfaz el punto inicial (Start) y final (End) en el tablero.
* **RF-5: Configuración de Obstáculos:** Debe permitir pintar muros y obstáculos en celdas vacías mediante gestos del cursor (clic o arrastre).
* **RF-06: Animación del Recorrido:** La interfaz debe mostrar dinámicamente el orden exacto en que los nodos fueron explorados por el algoritmo antes de revelar la ruta.
* **RF-07: Visualización de Ruta Final:** Debe resaltar el camino óptimo desde el inicio hasta el objetivo en color amarillo tras concluir la animación.
* **RF-08: Estadísticas de Búsqueda:** El sistema debe calcular y mostrar el número de nodos explorados y la longitud del camino resultante.
* **RF-09: Tiempo de Ejecución:** El backend debe medir el tiempo exacto que tarda el algoritmo de búsqueda en microsegundos/milisegundos y mostrarlo en la interfaz.
* **RF-10: Carga de Laberintos Predefinidos:** Debe permitir cargar 5 laberintos semilla en memoria mediante consultas a la API.
* **RF-11: Comparativa de Rendimiento:** La interfaz debe mostrar una tabla comparativa del comportamiento de BFS y DFS (pasos, nodos visitados, tiempo) del laberinto actual.

### Requerimientos No Funcionales (RNF)
* **RNF-01: Desacoplamiento (Mantenibilidad):** La lógica de búsqueda debe ejecutarse exclusivamente en el backend y estar separada de la capa de presentación Flask.
* **RNF-02: Portabilidad y Contenerización:** Todo el entorno debe poder desplegarse de manera aislada utilizando Docker y orquestarse mediante Docker Compose.
* **RNF-03: Autonomía Algorítmica (Restricción):** Queda terminantemente prohibido el uso de librerías externas de redes/grafos (como NetworkX) o APIs de Inteligencia Artificial para resolver la búsqueda.
* **RNF-04: Almacenamiento Volátil (Restricción):** El sistema no debe requerir motores de base de datos relacionales o documentales; toda la persistencia de mapas e historial se maneja en memoria.
* **RNF-05: Seguridad y CORS:** El backend de Flask debe incluir políticas de Cross-Origin Resource Sharing (CORS) restrictivas para aceptar únicamente llamadas legítimas desde el cliente web.
* **RNF-06: Rendimiento de Renderizado:** La interfaz interactiva del laberinto debe ser fluida, soportando eventos de mouse en tiempo real sin recargar el navegador.



## 4. Algoritmos de Búsqueda Implementados

El núcleo del sistema de resolución de laberintos de **RoboMaze** reside en la implementación pura y sin dependencias externas de dos de los algoritmos de búsqueda no informada más representativos en inteligencia artificial: **BFS** y **DFS**.

### 4.1. Búsqueda en Anchura (Breadth-First Search - BFS)

La búsqueda en anchura es un algoritmo de exploración sistemática diseñado para recorrer o buscar en estructuras de grafos y cuadrículas bidimensionales. BFS es óptimo en cuadrículas no ponderadas, lo que significa que **garantiza encontrar el camino que contiene la menor cantidad de pasos (el más corto)** entre el inicio y el destino.

#### Estructura y Funcionamiento Técnico
- **Estructura de Datos:** Utiliza una cola FIFO (First-In, First-Out) implementada mediante `collections.deque` de la biblioteca estándar de Python para obtener costos de operación constantes $O(1)$ al insertar (`append`) y extraer (`popleft`).
- **Control de Ciclos:** Mantiene un conjunto de dispersión (`visited_set`) que registra las coordenadas de las celdas ya ingresadas en la cola. Esto previene re-exploraciones infinitas y ciclos sobre celdas ya visitadas.
- **Reconstrucción del Camino:** Mapea el flujo de exploración utilizando un diccionario `came_from` que actúa como puntero al nodo padre. Al alcanzar el objetivo, se retrocede de fin a inicio reconstruyendo la ruta.

#### Código Completo de la Implementación (`BFSSolver`)
```python
from collections import deque
from typing import List, Tuple

class BFSSolver:
    def solve(self, grid: List[List[int]], start: Tuple[int, int], end: Tuple[int, int]) -> Tuple[bool, List[Tuple[int, int]], List[Tuple[int, int]]]:
        if not grid or not grid[0]:
            return False, [], []
        
        rows, cols = len(grid), len(grid[0])
        
        # Validar límites
        if not (0 <= start[0] < rows and 0 <= start[1] < cols):
            return False, [], []
        if not (0 <= end[0] < rows and 0 <= end[1] < cols):
            return False, [], []
            
        # Si inicio o fin son obstáculos
        if grid[start[0]][start[1]] == 1 or grid[end[0]][end[1]] == 1:
            return False, [], []
            
        if start == end:
            return True, [start], [start]

        queue = deque([start])
        visited_set = {start}
        visited = []
        came_from = {}
        
        # Direcciones: Arriba, Abajo, Izquierda, Derecha (Sin Diagonales)
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        success = False
        
        while queue:
            current = queue.popleft()
            visited.append(current)
            
            if current == end:
                success = True
                break
                
            for dr, dc in directions:
                nr, nc = current[0] + dr, current[1] + dc
                if 0 <= nr < rows and 0 <= nc < cols:
                    if grid[nr][nc] == 0:
                        neighbor = (nr, nc)
                        if neighbor not in visited_set:
                            visited_set.add(neighbor)
                            came_from[neighbor] = current
                            queue.append(neighbor)
                            
        path = []
        if success:
            curr = end
            while curr != start:
                path.append(curr)
                curr = came_from[curr]
            path.append(start)
            path.reverse()
            
        return success, path, visited
```

---

### 4.2. Búsqueda en Profundidad (Depth-First Search - DFS)

La búsqueda en profundidad explora las ramas de un grafo de forma exhaustiva antes de retroceder (backtracking). DFS prioriza ir lo más profundo posible en la cuadrícula antes de volver atrás, por lo que **no garantiza de ninguna manera encontrar el camino más corto** en cuadrículas bidimensionales.

#### Estructura y Funcionamiento Técnico
- **Estructura de Datos:** Utiliza una pila LIFO (Last-In, First-Out) implementada mediante una lista estándar de Python (`list`), manipulando los elementos con `.append()` para ingresar celdas y `.pop()` para extraer la última ingresada.
- **Control de Ciclos:** Al igual que BFS, hace uso de un `visited_set` de control para asegurar que ningún nodo sea ingresado a la pila más de una vez.
- **Backtracking:** Si el algoritmo se encuentra en un callejón sin salida (todas las celdas adyacentes son obstáculos o ya fueron visitadas), el método `.pop()` saca de la pila la celda de la bifurcación anterior para continuar explorando otras ramas.

#### Código Completo de la Implementación (`DFSSolver`)
```python
from typing import List, Tuple

class DFSSolver:
    def solve(self, grid: List[List[int]], start: Tuple[int, int], end: Tuple[int, int]) -> Tuple[bool, List[Tuple[int, int]], List[Tuple[int, int]]]:
        if not grid or not grid[0]:
            return False, [], []
        
        rows, cols = len(grid), len(grid[0])
        
        # Validar límites
        if not (0 <= start[0] < rows and 0 <= start[1] < cols):
            return False, [], []
        if not (0 <= end[0] < rows and 0 <= end[1] < cols):
            return False, [], []
            
        # Si inicio o fin son obstáculos
        if grid[start[0]][start[1]] == 1 or grid[end[0]][end[1]] == 1:
            return False, [], []
            
        if start == end:
            return True, [start], [start]

        stack = [start]
        visited_set = {start}
        visited = []
        came_from = {}
        
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        success = False
        
        while stack:
            current = stack.pop()
            visited.append(current)
            
            if current == end:
                success = True
                break
                
            for dr, dc in directions:
                nr, nc = current[0] + dr, current[1] + dc
                if 0 <= nr < rows and 0 <= nc < cols:
                    if grid[nr][nc] == 0:
                        neighbor = (nr, nc)
                        if neighbor not in visited_set:
                            visited_set.add(neighbor)
                            came_from[neighbor] = current
                            stack.append(neighbor)
                            
        path = []
        if success:
            curr = end
            while curr != start:
                path.append(curr)
                curr = came_from[curr]
            path.append(start)
            path.reverse()
            
        return success, path, visited
```

---

### 4.3. Comparación de Algoritmos (Evidencia de Rendimiento)

A continuación, se detalla la comparación de rendimiento de los algoritmos BFS y DFS. Las métricas reflejan pruebas reales ejecutadas sobre el **Laberinto Clásico (Laberinto 1)** del catálogo de mapas predefinidos (dimensión $5 \times 5$, inicio en `(0,0)`, fin en `(4,4)`).

#### Tabla Comparativa de Métricas

| Métrica | BFS (Búsqueda en Anchura) | DFS (Búsqueda en Profundidad) | Análisis del Comportamiento |
| :--- | :---: | :---: | :--- |
| **Longitud de Ruta** | **9 pasos** | **13 pasos** | **BFS** garantiza la ruta óptima (más corta) en número de celdas. **DFS** toma la primera ruta profunda que encuentra, resultando en un camino subóptimo con bucles y desvíos innecesarios. |
| **Nodos Explorados** | **14 nodos** | **13 nodos** | **BFS** expande de forma circular, explorando más nodos circundantes. **DFS** avanzó en una sola dirección profunda y llegó al destino con una sola exploración lineal directa, explorando una celda menos en este mapa. |
| **Tiempo de Respuesta** | **0.0264 ms** | **0.0152 ms** | Ambos algoritmos resuelven la cuadrícula en fracciones de milisegundo. En espacios más grandes, **BFS** tiende a consumir más tiempo por la expansión radial, mientras que **DFS** puede ser más rápido si "elige" la bifurcación correcta. |
| **Garantía de Optimización** | **Sí (Óptimo)** | **No** | **BFS** siempre encuentra el menor número de celdas en laberintos no ponderados. **DFS** no es óptimo y depende totalmente del orden de inserción de las direcciones. |
| **Consumo de Memoria** | Mayor (Guarda frontera radial) | Menor (Guarda rama activa) | **BFS** mantiene en cola la frontera completa de exploración. **DFS** solo mantiene en la pila los nodos del camino actual y ramificaciones pendientes inmediatas. |

#### Evidencia del Comportamiento
- **BFS (Anchura):** Al resolver el Laberinto 1, BFS explora la cuadrícula de forma radial. La ruta final encontrada es directa: baja verticalmente por la columna 0, y luego avanza horizontalmente por la fila 4 hasta la meta.
- **DFS (Profundidad):** Al resolver el mismo laberinto, DFS sigue la primera rama disponible. Entra a un corredor sinuoso a la derecha en la fila 2, sube a la fila 0, avanza por la columna 4 y finalmente baja a la meta. Esto resulta en un camino un 44% más largo que el óptimo.

---



## 5. API REST

La comunicación se realiza mediante peticiones HTTP en el puerto `5000`.

### 1. Obtener Laberintos Predefinidos
* **Método:** `GET`
* **Ruta:** `/api/mazes`
* **Respuesta Exitosa (200 OK):**
  ```json
  {
    "1": {
      "name": "Laberinto Clásico",
      "grid": [[0, 1, 0], [0, 0, 0]],
      "start": {"row": 0, "col": 0},
      "end": {"row": 1, "col": 2}
    }
  }
  ```

### 2. Resolver Laberinto
* **Método:** `POST`
* **Ruta:** `/api/solve`
* **Cuerpo de la Petición (Predefinido):**
  ```json
  {
    "algorithm": "bfs",
    "maze_id": 1
  }
  ```
* **Cuerpo de la Petición (Personalizado):**
  ```json
  {
    "algorithm": "dfs",
    "custom_maze": [
      [0, 1, 0],
      [0, 0, 0]
    ],
    "start": {"row": 0, "col": 0},
    "end": {"row": 1, "col": 2}
  }
  ```
* **Respuesta Exitosa (200 OK):**
  ```json
  {
    "success": true,
    "path": [[0,0], [1,0], [1,1], [1,2]],
    "visited": [[0,0], [1,0], [1,1], [1,2]],
    "algorithm": "bfs",
    "execution_time": 0.045,
    "message": "Laberinto procesado exitosamente."
  }
  ```
* **Respuesta Fallida (400 Bad Request):**
  ```json
  {
    "error": "El campo 'algorithm' es requerido."
  }
  ```



## 6. Posibles Mejoras Futuras

1. **Implementación de Algoritmo A* (Estrella):**
   Agregar una búsqueda informada mediante heurísticas de distancia Manhattan para comparar su rendimiento respecto a BFS y DFS.
2. **Personalización del Tamaño de Cuadrícula:**
   Permitir que el usuario digite dimensiones personalizadas (ej. $15 \times 15$ o $20 \times 20$) en lugar del tamaño predeterminado de $10 \times 10$.
3. **Persistencia mediante Base de Datos Ligera:**
   Integrar SQLite o Redis para permitir al usuario guardar sus laberintos personalizados con nombres propios y recuperarlos posteriormente.
4. **Exportación de Reportes:**
   Implementar descargas de reportes PDF con las estadísticas comparativas de resolución y las rutas del agente para fines académicos.


## 7. Requisitos de Ejecución
Para desplegar y ejecutar el sistema de forma unificada, asegúrate de tener instalado:
- [Docker](https://docs.docker.com/get-docker/)
- [Docker Compose](https://docs.docker.com/compose/install/)


## 8. Instalación y Despliegue con Docker Compose (Recomendado)

1. Navega a la carpeta de la práctica:
   ```bash
   cd "Practica 4"
   ```

2. Construye y levanta los servicios en segundo plano:
   ```bash
   docker compose up --build -d
   ```

3. El sistema estará disponible en los siguientes puertos locales de tu navegador:
   - **Frontend (Web App)**: [http://localhost:5173/](http://localhost:5173/)
   - **Backend (API REST Flask)**: [http://localhost:5000/api](http://localhost:5000/api)

4. Para apagar los servicios:
   ```bash
   docker compose down
   ```



## 9. Ejecución en Modo Desarrollo Local (Sin Docker)

### Requisitos locales:
- Python 3.10+
- Node.js 18+ e npm

### 1. Iniciar el Backend (Flask)
```bash
cd robomaze_backend
pip install -r requirements.txt
export PYTHONPATH=.
python app/main.py
```
El servidor backend se iniciará en `http://localhost:5000`.

### 2. Iniciar el Frontend (React + Vite)
```bash
cd robomaze_frontend
npm install
npm run dev
```
El servidor web estará disponible en el puerto asignado por Vite (típicamente `http://localhost:5173` o `http://localhost:5174`).



## 9.1. Pruebas de Algoritmos por Consola
Si deseas probar únicamente la lógica matemática pura de los resolvedores de búsqueda sin levantar los servidores web, puedes ejecutar los scripts de prueba rápida:
- **BFS Test**: `python3 test_bfs.py`
- **DFS Test**: `python3 test_dfs.py`




