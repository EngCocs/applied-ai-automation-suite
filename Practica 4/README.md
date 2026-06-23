# RoboMaze Solver - Práctica 4 (IA1)

Este proyecto es un visualizador interactivo 2D para la resolución de laberintos mediante algoritmos de búsqueda por ruta en anchura (**BFS**) y en profundidad (**DFS**). Implementa una arquitectura en capas limpia, un backend en **Flask** y una interfaz interactiva moderna en **React + Vite** con **Tailwind CSS**.

---

## 🚀 Requisitos de Ejecución
Para desplegar y ejecutar el sistema de forma unificada, asegúrate de tener instalado:
- [Docker](https://docs.docker.com/get-docker/)
- [Docker Compose](https://docs.docker.com/compose/install/)

---

## 🛠️ Instalación y Despliegue con Docker Compose (Recomendado)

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

---

## 💻 Ejecución en Modo Desarrollo Local (Sin Docker)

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

---

## 📝 Pruebas de Algoritmos por Consola
Si deseas probar únicamente la lógica matemática pura de los resolvedores de búsqueda sin levantar los servidores web, puedes ejecutar los scripts de prueba rápida:
- **BFS Test**: `python3 test_bfs.py`
- **DFS Test**: `python3 test_dfs.py`

---

## 🎯 Lista de Requisitos Completados

### Obligatorios
- [x] **Cuadrícula Bidimensional**: Visualización interactiva 2D del laberinto.
- [x] **BFS Real**: Búsqueda en anchura sin usar librerías de terceros (NetworkX/etc.).
- [x] **DFS Real**: Búsqueda en profundidad sin usar librerías de terceros.
- [x] **Punto Inicio/Fin**: Permite posicionar las marcas de salida (S) y llegada (E) mediante clicks.
- [x] **Obstáculos**: Pintar y borrar muros libremente en el tablero.
- [x] **Recorrido Gráfico**: Animación paso a paso de los nodos descubiertos/explorados en orden.
- [x] **Camino Final**: Dibuja la ruta óptima/reconstruida en color amarillo al finalizar la búsqueda.
- [x] **Nodos Explorados**: Muestra la cantidad total de nodos explorados por el algoritmo.
- [x] **Tiempo de Ejecución**: Mide con precisión y muestra el tiempo de respuesta del resolvedor en milisegundos.
- [x] **Ejecución Independiente**: BFS y DFS se pueden disparar por separado.
- [x] **Backend en Python + API REST**: Endpoints listos en Flask (`GET /api/mazes` y `POST /api/solve`).
- [x] **Interfaz Web Interactiva**: Dashboard moderno Glassmorphism con Tailwind CSS.
- [x] **Arquitectura en Capas**: Estructura limpia (Presentation, Business, Data layers) en backend.
- [x] **Control de Versiones**: Historial limpio de cambios en repositorio Git/GitHub.
- [x] **5 Laberintos Predefinidos**: Pre-cargados en memoria para iniciar pruebas rápidas.
