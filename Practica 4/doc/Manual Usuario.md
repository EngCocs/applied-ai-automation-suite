# Manual de Usuario - RoboMaze Solver (Práctica 4)

Este documento detalla los pasos para instalar, desplegar y operar la aplicación **RoboMaze Solver**, diseñada para la visualización interactiva y comparación de los algoritmos de búsqueda BFS y DFS.

---

## 1. Requisitos de Instalación

Para desplegar la aplicación mediante contenedores, requiere tener instalado:
- **Docker** (Versión 20.10+)
- **Docker Compose** (Versión 2.0+)
- Un navegador web moderno (Google Chrome, Firefox, Microsoft Edge o Safari).

---

## 2. Despliegue del Sistema (Ejecución)

1. Abra una terminal en su sistema operativo y navegue a la carpeta de la práctica:
   ```bash
   cd "Practica 4"
   ```

2. Ejecute el comando de construcción y arranque de Docker Compose:
   ```bash
   docker compose up --build -d
   ```

3. Espere a que los contenedores se compilen e inicien. Puede verificar que estén corriendo con:
   ```bash
   docker ps
   ```
   Deberá observar dos contenedores activos:
   - `robomaze_frontend` (en el puerto `5173`)
   - `robomaze_backend` (en el puerto `5000`)

4. Una vez listos, ingrese a la aplicación web a través de su navegador en la dirección:
   --> **[http://localhost:5173/](http://localhost:5173/)**

5. Para apagar el sistema y liberar recursos, ejecute:
   ```bash
   docker compose down
   ```

---

## 3. Uso y Operación del Visualizador

La interfaz se divide en tres bloques principales: el **Panel de Control** (izquierda), la **Cuadrícula Interactiva** (centro) y el **Panel de Estadísticas y Comparación** (derecha/inferior).

### Paso 1: Carga de Mapas Predefinidos
En el **Panel de Control**, ubique la sección *Laberintos Predefinidos*. Dispone de 5 laberintos listos para pruebas:
- Presione cualquiera de los botones (**Maza 1** a **Maza 5**) para precargar las cuadrículas prediseñadas en la pantalla con sus posiciones predeterminadas de inicio (S) y fin (E).

![Carga de Laberintos Predefinidos](img/inicio.png)

### Paso 2: Dibujar Muros y Posiciones Personalizadas
Para editar o crear un laberinto desde cero, seleccione una herramienta en *Herramientas de Dibujo*:
- **Inicio (Start)**: Haga clic en cualquier celda para mover la bandera de inicio **S** (verde).
- **Destino (End)**: Haga clic en cualquier celda para mover la bandera de meta **E** (roja).
- **Pintar Pared**: Haga clic o arrastre el ratón sobre la cuadrícula manteniendo presionado el botón izquierdo para levantar muros de obstáculos (gris oscuro).
- **Borrar Casilla**: Haga clic o arrastre sobre las paredes levantadas para limpiar celdas y hacerlas caminables.

![Carga de Laberintos Predefinidos](img/herramientas.png)

![Búsqueda DFS Completada](img/construcion.png)

### Paso 3: Resolver y Visualizar Animaciones
1. Elija el algoritmo deseado en la sección superior (*BFS (Anchura)* o *DFS (Profundidad)*).
2. Ajuste la velocidad del recorrido animado con el deslizador *Velocidad Animación* (valores en milisegundos).
3. Presione el botón **Resolver Laberinto**.
4. Observe la animación:
   - Las celdas en exploración se pintarán secuencialmente en tonos azul/celeste.
   - Una vez finalizada la búsqueda, se trazará el camino óptimo o recorrido resultante en color amarillo brillante.

![Carga de Laberintos Predefinidos](img/animacion.png)

![Búsqueda DFS Completada](img/exito.png)

![Carga de Laberintos Predefinidos](img/fallo.png)

### Paso 4: Análisis de Resultados y Comparación
El **Panel de Estadísticas** muestra los siguientes datos recopilados en tiempo real:
- **Resultado**: Éxito (si el camino fue encontrado) o Fallido (si no hay paso).
- **Tiempo Búsqueda**: Duración del cómputo algorítmico en milisegundos.
- **Camino Final**: Número de pasos de la ruta.
- **Nodos Explorados**: Total de celdas visitadas en la cuadrícula.

Al pie del panel, la **Comparativa de Rendimiento** registrará y mantendrá los datos del último recorrido de BFS y DFS ejecutados sobre la misma estructura del laberinto, permitiéndole comparar el tiempo consumido y la longitud del camino de forma directa.

![Comparativa de Rendimiento](img/resultados.png)

### Paso 5: Limpieza
- **Limpiar Ruta**: Limpia el sombreado de la animación y la ruta amarilla para dejar la cuadrícula limpia.
- **Reiniciar Todo**: Restablece el laberinto a una cuadrícula vacía de $10 \times 10$ y borra todo el historial comparativo de estadísticas.


![Búsqueda DFS Completada](img/herramientas.png)