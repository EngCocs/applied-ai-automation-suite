# Manual de Usuario - Doctor Byte

Doctor Byte es un sistema experto interactivo y amigable diseñado para asistir a usuarios finales y técnicos de TI en la identificación, análisis y resolución de fallas comunes de hardware y software en computadoras. 

El sistema cuenta con una consola de administración centralizada basada en entorno web (desarrollada en React) y un canal conversacional automatizado a través de un bot de Telegram integrado con un motor de inferencia lógica de Prolog.



## 1. Guía Rápida de Inicio

Para utilizar el sistema de forma inmediata:
1. Inicie los servidores de frontend y backend del sistema.
2. Acceda a la dirección web local indicada (por defecto `http://localhost:5173`).
3. Verá la pestaña de **Diagnóstico** por defecto. Seleccione los síntomas que presenta su computadora y haga clic en **Obtener Diagnóstico**.



## 2. Pestaña 1: Interfaz de Diagnóstico (Vista del Cliente)

Esta pantalla está diseñada para realizar consultas de diagnóstico rápido de forma interactiva y visual.

### Características y Elementos de Interfaz:
1. **Cuadrícula de Selección de Síntomas:** Se presenta una lista de síntomas técnicos comunes (por ejemplo, `pantalla_azul`, `lentitud_extrema`, `ruido_ventilador`, `no_enciende`). Marque las casillas de los síntomas que correspondan exactamente al estado actual de su computadora.
2. **Sección de Síntomas Seleccionados:** Muestra de forma reactiva etiquetas de color azul para que el usuario verifique visualmente qué síntomas se están considerando en la evaluación lógica actual.
3. **Botón "Obtener Diagnóstico":** Envía la lista de síntomas al backend para que el motor Prolog ejecute el motor de inferencia (heurística del mejor ajuste y coincidencia exacta).
4. **Visualización del Resultado:** Muestra una tarjeta destacada con:
   - **Falla Deducida:** El diagnóstico lógico exacto o sugerido.
   - **Recomendación Técnica:** El conjunto de acciones correctivas y pasos sugeridos para resolver la falla.
   - **Tipo de Coincidencia:** Indica si el motor realizó un diagnóstico por coincidencia exacta o por coincidencia parcial.
5. **Botón "Limpiar Diagnóstico":** Desmarca todos los síntomas y reinicia la pantalla para comenzar un nuevo diagnóstico.

> **Ubicación de Imagen sugerida en la Interfaz:** 
> ![Interfaz de Diagnóstico de Doctor Byte](./img/1.png)



## 3. Pestaña 2: Estadísticas e Historial (Vista del Administrador)

Esta pestaña consolida el control de reportes y ofrece visualizaciones analíticas del comportamiento del sistema experto.

### Características y Elementos de Interfaz:
1. **Gráfica de Frecuencia de Fallas:** Construida con `Recharts`. Muestra una gráfica de barras que ilustra la cantidad de veces que se ha diagnosticado cada falla en el sistema. Es de gran utilidad para mantenimiento preventivo y control de incidencias frecuentes en una red de computadoras.
2. **Tabla de Historial Clínico:** Muestra los diagnósticos realizados en orden cronológico inverso. Cada fila incluye:
   - **ID Único:** Código generado para auditoría.
   - **Fecha y Hora:** Cuándo se ejecutó la consulta.
   - **Síntomas Presentados:** Los síntomas ingresados para ese diagnóstico.
   - **Falla Diagnosticada:** La conclusión unificada por Prolog.
   - **Origen:** Indica si la consulta se originó desde la interfaz **Web** o desde el **Bot de Telegram**.
   - **Estado:** "Pendiente" o "Resuelto".
3. **Acciones del Historial:**
   - **Botón "Resolver":** Permite cambiar el estado de un diagnóstico pendiente a resuelto para marcar que el equipo ya ha recibido servicio técnico.
   - **Botón "Eliminar":** Borra el registro de forma definitiva del historial. La gráfica de frecuencias se actualizará instantáneamente de forma automática.

> **Ubicación de Imagen sugerida en la Interfaz:**
> ![Estadísticas e Historial del Sistema](./img/2.png)

> ![Estadísticas e Historial del Sistema](./img/3.png)

> ![Estadísticas e Historial del Sistema](./img/4.png)

---

## 4. Pestaña 3: Base de Conocimiento (Gestión de Hechos)

Esta sección permite al administrador gestionar el conocimiento base del sistema experto (hechos dinámicos de Prolog).

### Gestión de Síntomas:
- **Síntomas Base (🔒 Base):** Síntomas esenciales integrados directamente en el núcleo del sistema experto que no se pueden borrar para prevenir la inconsistencia en las reglas fundamentales.
- **Creación de Síntomas:** Ingrese el identificador único del síntoma en minúsculas y separado por guiones bajos (ej. `pantalla_parpadea`).
- **Eliminación y Edición:** Los síntomas personalizados pueden eliminarse o renombrarse mediante una modal flotante interactiva.

### Gestión de Fallas:
- **Creación de Fallas:** Rellene el formulario especificando el identificador de la falla, la recomendación técnica detallada y asocie los síntomas obligatorios de la falla seleccionándolos en las casillas correspondientes.
- **Edición de Fallas:** Al hacer clic en "Editar", el formulario cargará todos los datos de la falla seleccionada. Al guardar, se actualizarán los hechos correspondientes en memoria y en el archivo lógico `.pl`.

> **Ubicación de Imagen sugerida en la Interfaz:**
> ![Gestión de Reglas Dinámicas](./img/5.png)

> ![Gestión de Reglas Dinámicas](./img/6.png)

> ![Gestión de Reglas Dinámicas](./img/7.png)


---

## 5. Pestaña 4: Gestión de Reglas de Inferencia

Las reglas permiten definir deducciones avanzadas y prioritarias en Prolog antes de que el motor recurra a la base de hechos básicos.

### Características y Funcionamiento:
1. **Lista de Reglas Activas:** Muestra el listado de reglas personalizadas configuradas en el archivo Prolog.
2. **Crear / Editar Regla de Usuario:**
   - Ingrese el nombre de la regla (que actuará como la falla final diagnosticada).
   - Escriba la recomendación técnica correspondiente.
   - Seleccione la combinación de síntomas que deben presentarse en conjunto para disparar la deducción lógica prioritariamente.
3. **Lógica de Ejecución:** Si el usuario selecciona los síntomas que satisfacen una regla activa, el motor de Prolog detendrá su búsqueda (corte lógico `!`) y retornará el diagnóstico definido en esta regla antes de evaluar cualquier otra coincidencia parcial o heurística base.

> ![Gestión de Reglas Dinámicas](./img/8.png)



## 6. Pestaña 5: Configuración del Bot de Telegram

Esta vista permite la orquestación técnica del bot conversacional de Telegram sin tener que modificar archivos de configuración ni reiniciar el servidor backend de Python.

### Parámetros Configurables:
1. **Estado del Bot (Activo / Inactivo):** Un switch visual que suspende o reactiva el bot instantáneamente.
2. **Token de la API de Telegram:** El token secreto otorgado por `@BotFather`.
3. **Mensaje de Bienvenida:** Saludo que el bot enviará al usuario al iniciar el chat con el comando `/start`.
4. **Mensaje de Fallo / Sin Diagnóstico:** Texto que enviará el bot si los síntomas ingresados no logran deducir ninguna falla específica.

> **Ubicación de Imagen sugerida en la Interfaz:**
> ![Gestión de Reglas Dinámicas](./img/image.png)



## 7. Interacción Conversacional con el Bot de Telegram

Los usuarios finales pueden realizar diagnósticos remotos enviando mensajes de texto directamente al bot de Telegram:

### Flujo de Trabajo y Comandos:
1. **Comando `/start`:** Inicia la interacción. El bot saludará con el **Mensaje de Bienvenida** configurado y le pedirá los síntomas del equipo.
2. **Ingreso de Síntomas:** Escriba los síntomas observados separados por comas. 
   * *Ejemplo correcto:* `pantalla_azul, lentitud_extrema, se_apaga_solo`
   * *Ejemplo correcto:* `lentitud_extrema`
3. **Resultado:** El bot enviará un mensaje estructurado con la falla diagnosticada y su respectiva recomendación técnica. Adicionalmente, creará una entrada automática en el historial del panel web con origen **Telegram** para control administrativo.

> **Ubicación de Imagen sugerida en la Interfaz:**
> ![Bot de Telegram en funcionamiento](./img/9.png)



## 8. Preguntas Frecuentes (FAQ)

#### ¿Cómo debo escribir los síntomas personalizados para evitar fallas?
Use minúsculas, sin caracteres especiales ni tildes, separando las palabras con guiones bajos (ej: `teclado_no_funciona`).

#### ¿Qué ocurre si ningún síntoma coincide con una falla conocida?
El sistema aplicará una regla de fallback devolviendo "Sin Diagnóstico" y sugerirá verificar los síntomas o consultar a un técnico especializado directamente.

#### ¿Por qué el bot de Telegram no responde después de ingresar el Token?
Asegúrese de activar el switch de **Bot Activo** en la pestaña de configuración web y valide que el token provisto sea correcto.
