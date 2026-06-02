# Manual de Usuario — Búsqueda de Rutas Más Cortas en Guatemala


Esta aplicación web te permite encontrar la **ruta más corta** entre ciudades de Guatemala, ver **todas las rutas posibles** ordenadas por distancia y **agregar nuevas conexiones** entre ciudades en tiempo real.

No se necesita saber programar para usarla, solo es de escribir el nombre de dos ciudades y la aplicación hará el resto.



## 1. Requisitos Previos

Antes de instalar la aplicación, asegúrate de tener los siguientes programas instalados en tu computadora:

| Programa | ¿Para qué se necesita? | ¿Cómo verificar si ya lo tengo? |
|---|---|---|
| **Python 3.x** | Es el lenguaje en el que está escrito el servidor. | Abre una terminal y escribe: `python3 --version` |
| **SWI-Prolog** | Es el motor lógico que calcula las rutas. | Escribe en la terminal: `swipl --version` |
| **pip** | Es el instalador de paquetes de Python. | Escribe en la terminal: `pip --version` |

> Si alguno de estos comandos muestra un error, significa que el programa no está instalado. Consulta las páginas oficiales para descargarlo:
> - Python: https://www.python.org/downloads/
> - SWI-Prolog: https://www.swi-prolog.org/download/stable
> - pip viene incluido con Python 3.4+.



## 2. Instalación y Ejecución

Sigue estos pasos en orden. Solo necesitas hacerlos **una vez**.

### Paso 1: Abrir una terminal

- En **Linux**: Presiona `Ctrl + Alt + T`.
- En **Windows**: Busca "CMD" o "PowerShell" en el menú de inicio.
- En **macOS**: Abre la aplicación "Terminal".

### Paso 2: Navegar a la carpeta del proyecto

Usa el comando `cd` para entrar a la carpeta donde se encuentra el proyecto. Por ejemplo:

```bash
cd ruta/a/la/carpeta/Practica1
```

### Paso 3: Crear un entorno virtual (recomendado)

Esto mantiene las dependencias del proyecto aisladas del resto de tu sistema:

```bash
python3 -m venv venv
```

### Paso 4: Activar el entorno virtual

```bash
# En Linux / macOS:
source venv/bin/activate

# En Windows:
venv\Scripts\activate
```

> Sabrás que está activo porque verás `(venv)` al inicio de la línea de tu terminal.

### Paso 5: Instalar las dependencias

```bash
pip install -r requirements.txt
```

Este comando instalará automáticamente Flask, pyswip y flask-cors.

### Paso 6: Ejecutar la aplicación

```bash
python app.py
```

Verás un mensaje similar a este:

```
 * Running on http://127.0.0.1:5000
```

### Paso 7: Abrir el navegador

Abre cualquier navegador web (Chrome, Firefox, Edge, etc.) y escribe en la barra de direcciones:

```
http://localhost:5000
```

¡Listo! La aplicación estará funcionando

---

## 3. Guía de Uso

### 3.1 Buscar la ruta más corta

1. En la sección **"Buscar Rutas"** (panel izquierdo), escribe el nombre de la **ciudad de origen** en el primer campo.
   - Ejemplo: `guatemala`

2. Escribe el nombre de la **ciudad de destino** en el segundo campo.
   - Ejemplo: `flores`

3. Haz clic en el botón azul **"Buscar"**.

4. La aplicación mostrará dos resultados:

   - **Ruta Más Corta**: Una tarjeta destacada con la ruta óptima representada visualmente como una cadena de ciudades conectadas por flechas, junto con la distancia total en kilómetros.

   - **Todas las Rutas Posibles**: Una tabla debajo con todas las combinaciones de rutas encontradas, ordenadas de la más corta a la más larga.

![Captura de búsqueda exitosa](/Practica1/doc/img/1.png)
![Captura de búsqueda exitosa](/Practica1/doc/img/2.png)

>  **Ciudades disponibles por defecto**: guatemala, antigua, escuintla, cobán, chiquimula, quetzaltenango, puerto barrios, flores, mazatenango, huehuetenango.
>
> Escribe los nombres **en minúsculas** y sin tildes. Para ciudades con dos palabras, usa guion bajo: `puerto_barrios`.

---

### 3.2 Agregar una nueva conexión

¿Quieres agregar una carretera que no existe en el sistema? Puedes hacerlo sin reiniciar la aplicación.

1. En la sección **"Agregar Conexión"** (panel derecho), llena los tres campos:
   - **Origen**: Nombre de la primera ciudad (ejemplo: `zacapa`).
   - **Destino**: Nombre de la segunda ciudad (ejemplo: `chiquimula`).
   - **Distancia (km)**: La distancia en kilómetros entre ambas (ejemplo: `35`).

2. Haz clic en el botón verde **"Agregar"**.

3. Verás una notificación verde en la esquina superior derecha confirmando que la conexión fue agregada exitosamente.

4. Ahora puedes buscar rutas que incluyan la nueva conexión.

![Captura de búsqueda exitosa](/Practica1/doc/img/3.png)

![Captura de búsqueda exitosa](/Practica1/doc/img/4.png)

![Captura de búsqueda exitosa](/Practica1/doc/img/5.png)

>  **Importante**: Las conexiones agregadas son **temporales**. Si reinicias el servidor (`python app.py`), las conexiones nuevas se perderán. Solo las ciudades y carreteras que están en el archivo `rutas.pl` son permanentes.

---

### 3.3 Limpiar los resultados

Para iniciar una nueva búsqueda desde cero:

1. Haz clic en el botón **"Limpiar"** (junto al botón Buscar).

2. Esto borrará:
   - El texto de los campos de origen y destino.
   - Los resultados de la búsqueda anterior (tarjeta y tabla).

3. El cursor se posicionará automáticamente en el campo de origen para que puedas escribir de inmediato.

---

### 3.4 ¿Qué pasa si ocurre un error?

Si introduces una ciudad que no existe en el sistema o no hay ningún camino posible entre las dos ciudades, la aplicación mostrará un mensaje de error claro explicando qué salió mal.

![Captura de búsqueda exitosa](/Practica1/doc/img/6.png)

**Errores comunes y cómo resolverlos**:

| Error | Causa probable | Solución |
|---|---|---|
| "No se encontró ninguna ruta" | Las ciudades no están conectadas por ningún camino. | Verifica los nombres o agrega conexiones intermedias. |
| "No se pudo conectar con el servidor" | El servidor Flask no está corriendo. | Abre la terminal y ejecuta `python app.py`. |
| Los campos aparecen vacíos al buscar | Olvidaste escribir una ciudad. | Asegúrate de llenar ambos campos antes de buscar. |

---

## 4. Ciudades y Conexiones Predeterminadas

La aplicación viene con **10 ciudades reales de Guatemala** ya configuradas:

| # | Ciudad |
|---|--------|
| 1 | Guatemala |
| 2 | Antigua |
| 3 | Escuintla |
| 4 | Cobán |
| 5 | Chiquimula |
| 6 | Quetzaltenango |
| 7 | Puerto Barrios |
| 8 | Flores |
| 9 | Mazatenango |
| 10 | Huehuetenango |

Y las siguientes carreteras con distancias aproximadas en kilómetros:

| Origen | Destino | Distancia |
|--------|---------|-----------|
| Guatemala | Antigua | 40 km |
| Guatemala | Escuintla | 60 km |
| Guatemala | Cobán | 210 km |
| Guatemala | Chiquimula | 170 km |
| Guatemala | Quetzaltenango | 200 km |
| Guatemala | Puerto Barrios | 300 km |
| Guatemala | Flores | 490 km |
| Antigua | Escuintla | 40 km |
| Escuintla | Mazatenango | 110 km |
| Mazatenango | Quetzaltenango | 50 km |
| Quetzaltenango | Huehuetenango | 90 km |
| Cobán | Flores | 250 km |
| Chiquimula | Puerto Barrios | 190 km |

> Todas las conexiones son **bidireccionales**: si puedes ir de Guatemala a Antigua, también puedes ir de Antigua a Guatemala.

---

## 5. Preguntas Frecuentes

**¿Necesito internet para usar la aplicación?**
Solo la primera vez que abras la página, ya que el diseño visual (Tailwind CSS y la fuente Inter) se cargan desde internet. Después de eso, puedes trabajar sin conexión.

**¿Puedo agregar ciudades de otros países?**
Sí. El sistema no valida si la ciudad es de Guatemala. Puedes agregar cualquier nombre como origen o destino.

**¿Cómo detengo el servidor?**
En la terminal donde ejecutaste `python app.py`, presionar `Ctrl + C`.


