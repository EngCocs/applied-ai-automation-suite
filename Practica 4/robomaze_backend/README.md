# RoboMaze Backend

API REST construida con Flask y arquitectura en capas para la resolución de laberintos mediante algoritmos de búsqueda.

## Manual Técnico

### Arquitectura del Proyecto
El proyecto implementa una arquitectura limpia en capas:
- **Presentation Layer (`app/api`):** Maneja las rutas HTTP, peticiones y respuestas mediante Flask Blueprints.
- **Business Logic Layer (`app/services`):** Contiene los casos de uso del sistema (resolución de laberintos) y delega la ejecución a los resolvedores BFS/DFS.
- **Data Access Layer (`app/data`):** Suministra los datos estáticos en memoria (5 laberintos predefinidos).
- **Data Models (`app/models`):** Define estructuras y reglas de validación usando Python `dataclasses`.

### Endpoints
- `POST /api/solve`: Envía un laberinto personalizado o el ID de uno predefinido para resolverlo mediante BFS o DFS.
- `GET /api/mazes`: Obtiene los laberintos predefinidos en el sistema.

---

## Manual de Usuario

### Instalación
1. Instalar las dependencias requeridas:
   ```bash
   pip install -r requirements.txt
   ```
2. Ejecutar la aplicación:
   ```bash
   python app/main.py
   ```
