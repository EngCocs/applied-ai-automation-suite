# Manual de Usuario - SmartInvoice (Práctica 3)

Este manual detalla los pasos de instalación, configuración, despliegue, operación y solución de problemas del sistema **SmartInvoice**. La aplicación permite automatizar la digitalización de facturas (mediante OpenCV y EasyOCR), realizar validaciones contables y registrar los datos automáticamente en un ERP contable local a través de un robot de navegación (RPA con Playwright Firefox).

---

## 1. Requisitos del Sistema

### Requisitos Mínimos de Hardware
* **Procesador**: CPU de 2 núcleos (se prefiere de 4 núcleos debido a la carga computacional de PyTorch y EasyOCR).
* **Memoria RAM**: 4 GB mínimos (se recomiendan 8 GB para asegurar un rendimiento óptimo de los servicios contenerizados).
* **Almacenamiento**: 2 GB de espacio libre en disco para las imágenes base de Docker y cachés locales.

### Requisitos de Software
* **Sistema Operativo**: Compatible con Linux (Debian, Ubuntu, Fedora, CentOS, etc.), macOS o Windows 10/11 con WSL2 habilitado.
* **Docker**: Versión 20.10 o superior.
* **Docker Compose**: Versión 2.0 o superior.
* **Conexión a Internet**: Requerida únicamente para la primera descarga de imágenes base y la inicialización de los modelos de inteligencia artificial y navegadores automatizados.

---

## 2. Configuración Inicial del Entorno

1. Abre una terminal y colócate en la raíz del proyecto:
   ```bash
   cd "/home/engel/Escritorio/Github/-IA1-_VACASJUN2026_EngelEmilioCocRaxjal_202200314/Practica 3"
   ```
2. Modifica o crea el archivo de configuración `.env` en la ruta `/backend/.env`. A continuación, se detalla el bloque completo de variables de entorno requeridas:


3. **Creación del Enlace Simbólico**: Para que Docker Compose asocie las variables de entorno de la raíz al compilar y enlazar los contenedores, ejecuta desde la carpeta raíz del proyecto:
   ```bash
   ln -s backend/.env .env
   ```

---

## 3. Despliegue del Sistema (Ejecución)

Para construir las imágenes e iniciar todos los servicios del proyecto (Base de datos PostgreSQL, Backend FastAPI y Frontend React/Nginx), ejecuta la siguiente línea de comandos en tu terminal dentro de la raíz de la carpeta `Practica 3/`:

```bash
docker compose up --build -d
```

### Verificar el estado de los contenedores
Ejecuta el siguiente comando para verificar que los servicios estén activos y saludables:
```bash
docker compose ps
```
Deberías ver listados tres contenedores activos:
1. `smartinvoice_db` (Base de datos relacional corriendo internamente en el puerto `5432`)
2. `smartinvoice_backend` (Backend de FastAPI en el puerto `8000`)
3. `smartinvoice_frontend` (Aplicación cliente de React en el puerto `3001`)

> [!NOTE]
> En el primer arranque, el contenedor del backend descargará en segundo plano los modelos de EasyOCR y el binario de Firefox para Playwright. Estos archivos se almacenarán de forma persistente en tu máquina host gracias a las carpetas montadas `easyocr_cache/` y `playwright_cache/`. Los arranques subsecuentes serán instantáneos (menos de 1 segundo).

---

## 4. Uso de la Aplicación (Paso a Paso)

### Paso 1: Inicio de Sesión
1. Abre tu navegador web de preferencia e ingresa a la URL:
   * **[http://localhost:3001](http://localhost:3001)** (o a la dirección IP pública configurada en tu red, ej. `http://100.56.227.169:3001`).
2. Loguéate utilizando las credenciales administrativas sembradas por defecto en el sistema:
   * **Usuario**: `admin`
   * **Contraseña**: `admin`


![Captura de búsqueda exitosa](./image.png)

### Paso 2: Subir y Procesar Facturas
1. En la barra lateral o panel superior, haz clic en **Subir Factura** (o arrastra un archivo de imagen o PDF en la zona interactiva).
2. Selecciona un archivo de factura válido (formatos admitidos: `.pdf`, `.png`, `.jpg`, `.jpeg`).
3. El sistema aplicará filtros inteligentes en OpenCV (Escala de grises, Gaussian Blur, y Otsu Threshold) y digitalizará la información mediante el OCR.

![Captura de búsqueda exitosa](./Captura%20desde%202026-06-19%2022-44-38.png)

### Paso 3: Entender los Estados de Validación Automática
Una vez cargado el documento, aparecerá en la tabla con uno de los siguientes estados:

* **Procesado (Badge Verde)**:
  Se muestra cuando el NIT fue identificado correctamente y el Subtotal + Impuestos (IVA 12%) es matemáticamente idéntico al Total de la factura. El botón de **Ejecutar RPA** (icono de CPU morado) estará habilitado.
* **Pendiente (Badge Amarillo - Alertas)**:
  Aparece si el documento contiene montos, pero no se leyó el NIT o la suma de montos no cuadra (descuadre matemático). El sistema muestra alertas descriptivas para ayudar al administrador. Para estas facturas, se desactiva el botón de RPA y aparecen dos opciones de revisión manual:
  * **Aprobar (Check verde)**: Fuerza el estado a `Procesado` para habilitar el RPA.
  * **Rechazar (Cruz roja)**: Cambia el estado a `Rechazado` para descartarla.
* **Rechazado (Badge Gris)**:
  El sistema detecta automáticamente que es un documento basura o sin relación a una factura cuando el Subtotal y el Total se parsean como `0.0`. Se guarda directamente como `Rechazado` sin ensuciar la cola del administrador.

![Captura de búsqueda exitosa](./Captura%20desde%202026-06-19%2022-44-49.png)

### Paso 4: Ejecutar la Automatización RPA
1. En la tabla de facturas, ubica una factura que esté en estado **Procesado**.
2. Haz clic en el botón morado de **Ejecutar RPA (CPU)**.
3. El sistema levantará un navegador Firefox en segundo plano, navegará al formulario contable simulado de la API y registrará el NIT, el Folio de factura y el Monto total de forma automática en milisegundos.
4. Para constatar el ciclo completo ejecutado por el bot, puedes ver los logs del contenedor ejecutando en tu terminal:
   ```bash
   docker logs --tail 30 smartinvoice_backend
   ```
   **Logs del Bot de Playwright:**
   ```text
   [RPA] Iniciando robot Playwright para procesar factura ID 1...
   [RPA] Lanzando navegador Firefox en modo headless...
   [RPA] Navegando a la URL del ERP local: http://localhost:8000/rpa-test-form
   [RPA] Completando NIT: 3940360-9
   [RPA] Completando Folio Factura: FAC-00008
   [RPA] Completando Total: 1299.56
   [RPA] Enviando formulario contable...
   [RPA] Transacción ingresada exitosamente en el ERP simulado.
   ```

---

### Paso 5: Gestión de Proveedores
Para registrar y mantener el catálogo de proveedores autorizados en el sistema:
1. Haz clic en la pestaña **Proveedores** del menú de navegación.
2. **Registrar un Proveedor**: Escribe el "Nombre de la Empresa", el "NIT de Proveedor" y el "Correo de Contacto" en el formulario del panel izquierdo y haz clic en **Registrar**. Esto almacenará al proveedor en la base de datos PostgreSQL.
3. **Identificación Automática**: Una vez registrado, al subir cualquier factura que contenga el NIT de dicho proveedor, el sistema la enlazará de manera automática y mostrará su nombre en la tabla en lugar de "Desconocido".
4. **Editar o Eliminar**: En la tabla de la derecha ("Proveedores Activos"), haz clic en el icono azul de editar (lápiz) para modificar los datos, o en el icono rojo (papelera) para borrar el proveedor de forma definitiva.

![Captura de búsqueda exitosa](./Captura%20desde%202026-06-19%2022-44-58.png)



![Captura de búsqueda exitosa](./Captura%20desde%202026-06-19%2022-45-06.png)

### Paso 6: Generar Reportes y Envío de Correos
1. En la parte superior de la tabla de facturas, encontrarás los botones para exportar y descargar reportes consolidados en los formatos: **PDF**, **Excel** y **CSV**.
2. Puedes filtrar las facturas por estado previo a la descarga.
3. Puedes utilizar la opción **Enviar por Correo** para ingresar el email de tu elección y remitir el archivo adjunto directamente utilizando el servidor de correo SMTP configurado en el sistema.

![Captura de búsqueda exitosa](./Captura%20desde%202026-06-19%2022-44-44.png)

## 5. Preguntas Frecuentes y Solución de Problemas (FAQs)

#### 1. El inicio de sesión se queda cargando y me da error "Network Error" (Error de Red)
* **Solución**: Esto ocurre porque el frontend de React está intentando consultar la API en una dirección o puerto incorrecto. Verifica que el parámetro `VITE_API_URL` en tu archivo `.env` de la raíz sea idéntico a la IP pública de tu servidor (o máquina virtual) en el puerto `8000` (ej: `http://100.56.227.169:8000`). Si realizaste cambios, debes reconstruir el frontend ejecutando:
  ```bash
  docker compose up --build -d frontend
  ```

#### 2. El botón de RPA (CPU) lanza un mensaje de error o no realiza ninguna acción
* **Solución**: Revisa los logs del backend con `docker logs smartinvoice_backend`. Asegúrate de que la descarga de Firefox en segundo plano haya concluido de forma exitosa (debe imprimir `[RPA] Navegador Firefox de Playwright listo para su uso`). Si el contenedor no tiene salida de red y falló la descarga, asegúrate de conectarlo a internet y reiniciar el servicio.

#### 3. No me llegan los reportes de facturas al correo electrónico ingresado
* **Solución**: Revisa los parámetros SMTP en tu `.env`. Si usas una cuenta de Gmail en `SMTP_USER`, debes generar y utilizar una **Contraseña de Aplicación** especial provista por Google dentro de la configuración de seguridad de tu cuenta, en lugar de utilizar tu contraseña habitual.
