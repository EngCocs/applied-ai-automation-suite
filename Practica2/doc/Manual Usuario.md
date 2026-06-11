# Manual de Usuario - SmartBot (Práctica 2)

Este manual detalla los pasos de instalación, configuración, despliegue y uso del sistema **SmartBot**. El sistema consta de un panel administrativo web para gestionar categorías/FAQs y un bot de Telegram que responde preguntas frecuentes a los estudiantes.

---

## 1. Requisitos del Sistema

Para ejecutar esta aplicación necesitas contar con los siguientes elementos instalados en tu sistema:
* **Docker** (versión 20.10 o superior)
* **Docker Compose** (versión 2.0 o superior)
* Conexión a Internet (para descargar imágenes y conectar con la API de Telegram)

---

## 2. Configuración Inicial del Entorno

1. Ubícate en la raíz del proyecto `Practica2`.
2. Encontrarás el archivo de configuración `.env`. Si no existe, créalo con el siguiente contenido:

```env
# Configuración de PostgreSQL
POSTGRES_USER=postgres
POSTGRES_PASSWORD=tu_password_seguro
POSTGRES_DB=smartbot_db

# Credenciales del Administrador (Requeridas por la práctica)
ADMIN_USER=IA1-User
ADMIN_PASSWORD=IA1-password@_new

# Configuración del Bot (Obtén este token desde @BotFather en Telegram)
TELEGRAM_BOT_TOKEN=tu_token_aqui_123456789
```

> [!IMPORTANT]
> Debes reemplazar `tu_token_aqui_123456789` con un token real provisto por `@BotFather` en Telegram para que el bot pueda responder y procesar mensajes reales.

---

## 3. Despliegue del Sistema (Ejecución)

Para compilar las imágenes e iniciar todos los servicios del proyecto (Base de datos, Backend y Frontend), ejecuta la siguiente línea de comandos en tu terminal dentro de la raíz de la carpeta `Practica2`:

```bash
docker compose up --build -d
```

### Verificar que los contenedores estén corriendo
Ejecuta el siguiente comando para verificar el estado de los servicios:
```bash
docker ps
```
Deberías ver listados tres contenedores activos:
1. `smartbot_db` (PostgreSQL en el puerto `5434` del host)
2. `smartbot_api` (Backend Flask en el puerto `8000`)
3. `smartbot_web` (Frontend React en el puerto `5174`)

### Detener el sistema
Cuando desees pausar la ejecución del proyecto y remover los contenedores, ejecuta:
```bash
docker compose down
```

---

## 4. Uso de la Aplicación Administrativa (Web)

### Paso 1: Acceder al Panel e Iniciar Sesión
Abre tu navegador de preferencia e ingresa a la dirección:
* **[http://localhost:5174](http://localhost:5174)**

Verás la pantalla de inicio de sesión. Utiliza las credenciales semilla especificadas en tu configuración:
* **Usuario:** `IA1-User`
* **Contraseña:** `IA1-password@_new`

![Captura de búsqueda exitosa](/Practica2/doc/img/login.png)


### Paso 2: Administrar Preguntas Frecuentes (FAQs)
Una vez iniciada la sesión, estarás en la pestaña **Preguntas (FAQs)**.
* **Crear FAQ:** En el panel superior, selecciona la categoría asociada, escribe la pregunta, la respuesta y presiona **Guardar FAQ**.
* **Editar FAQ:** Presiona el botón amarillo **Editar** en cualquier fila de la tabla. Los campos se cargarán arriba para que puedas actualizarlos.
* **Eliminar FAQ:** Presiona el botón rojo **X** para borrar definitivamente la pregunta frecuente.

![Captura de búsqueda exitosa](/Practica2/doc/img/preguntas.png)

![Captura de búsqueda exitosa](/Practica2/doc/img/editar.png)


### Paso 3: Administrar Categorías
Haz clic en la pestaña **Categorías** en el menú de navegación.
* Puedes añadir nuevas categorías temáticas (ej: "Pagos de Matrícula") escribiendo el nombre y presionando **Guardar**.
* Puedes editar nombres existentes o eliminarlos del sistema.

![Captura de búsqueda exitosa](/Practica2/doc/img/categoria.png)

### Paso 4: Ajustes del Bot
Haz clic en la pestaña **Ajustes del Bot** para configurar parámetros globales del sistema, como el ID del grupo de notificaciones de Telegram. Escribe el ID del grupo (ej: `-100123456789`) y presiona **Guardar Ajustes**.

![Captura de búsqueda exitosa](/Practica2/doc/img/id.png)

### Paso 5: Estadísticas
Haz clic en la pestaña **Estadísticas** para ver las estadísticas del sistema, como el número total de consultas y las últimas consultas.

![Captura de búsqueda exitosa](/Practica2/doc/img/image.png)

### Paso 6: Cerrar Sesión
Haz clic en el botón rojo **Cerrar Sesión** en la esquina superior derecha para limpiar de forma segura tus credenciales del navegador.

---

## 5. Uso del Bot de Telegram (Estudiantes)

### Paso 1: Iniciar el Bot
1. Busca el bot en tu aplicación de Telegram usando su nombre de usuario (ej: `@MiSmartBot_bot`).
2. Haz clic en el botón **Iniciar** o escribe el comando `/start`.
3. El bot te responderá con un saludo de bienvenida: 
   * *"¡Hola! Soy tu bot de preguntas frecuentes. Escríbeme tu duda y con gusto te responderé."*

### Paso 2: Realizar Consultas
Escribe palabras clave o dudas completas en lenguaje natural. El bot buscará coincidencias parciales y devolverá la respuesta.

![Captura de búsqueda exitosa](/Practica2/doc/img/telegram.png)

### Paso 3: Registro de logs en tiempo real
Cada interacción con el bot se registra automáticamente en la base de datos PostgreSQL, asociando el nombre de usuario de Telegram, la consulta realizada, la respuesta enviada y la marca de tiempo de la interacción.
