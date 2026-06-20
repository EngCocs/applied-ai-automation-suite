# Manual Técnico - SmartInvoice (Práctica 3)

Este documento describe detalladamente la arquitectura, el diseño técnico, el modelo de datos, los algoritmos de procesamiento y el flujo de automatización del sistema **SmartInvoice**, una plataforma inteligente para el procesamiento y validación automatizada de facturas mediante Visión por Computadora (OpenCV), Reconocimiento Óptico de Caracteres (EasyOCR) y Automatización Robótica de Procesos (RPA con Playwright Firefox).

---

## Requerimientos del Sistema

### Requerimientos Funcionales (RF)
* **RF-01: Autenticación de Administradores**: El sistema debe restringir el panel administrativo web y los endpoints sensibles a usuarios autenticados mediante tokens JWT (JSON Web Tokens).
* **RF-02: Carga de Documentos (PDF o Imagen)**: El sistema debe permitir subir facturas en formatos PDF, PNG, JPG y JPEG con un tamaño máximo de 10MB.
* **RF-03: Preprocesamiento de Imagen (CV)**: El sistema debe aplicar filtros de Visión por Computadora (Escala de grises, Desenfoque Gaussiano para reducción de ruido y Binarización de Otsu) para optimizar la legibilidad del texto previo al OCR.
* **RF-04: Extracción de Texto (OCR)**: El sistema debe extraer el texto del documento utilizando un motor OCR bilingüe (español/inglés) compatible con arquitecturas de CPU.
* **RF-05: Parseo Estructurado de Campos**: Mediante expresiones regulares robustas, el sistema debe identificar automáticamente:
  * Número de factura (tolerando espacios y normalizándolo con guiones).
  * Fecha de emisión (DD/MM/AAAA, AAAA-MM-DD, etc. con auto-corrección de separadores).
  * Nombre del proveedor.
  * NIT del proveedor (formato guatemalteco, tolerando espacios/guiones).
  * Monto Subtotal, Impuestos (IVA 12%) y Total (parseador decimal flexible que distingue puntos y comas).
* **RF-06: Clasificación y Validación Automática**: Al procesar el documento, el sistema validará la coherencia contable y clasificará el registro en uno de los siguientes estados:
  * **Procesado**: Si cuadra matemáticamente (`Subtotal + IVA == Total` con margen de Q0.05) y se detecta el NIT del proveedor.
  * **Rechazado**: Si el subtotal y el total son Q0.00 (documentos basura/no relacionados a facturas).
  * **Pendiente**: Si contiene montos válidos pero presenta descuadre matemático o falta el NIT (requiere revisión manual).
* **RF-07: Gestión y Operaciones del Administrador**: El administrador debe poder aprobar (cambiar estado a `Procesado`) o rechazar (cambiar a `Rechazado`) de forma manual las facturas en estado `Pendiente`.
* **RF-08: Integración RPA con Playwright**: Para facturas en estado `Procesado`, el sistema debe ejecutar un bot en segundo plano que abra un navegador Firefox headless, navegue a un formulario ERP simulado, rellene los campos de NIT, Folio de factura y Total, lo envíe y guarde la referencia de la transacción en la bitácora de auditoría.
* **RF-09: Generación de Reportes**: El sistema debe exportar listados de facturas en PDF, Excel y CSV filtrables por estado, además de permitir su envío automático por correo electrónico SMTP.

### Requerimientos No Funcionales (RNF)
* **RNF-01: Arquitectura Limpia y Modular**: El backend debe estructurarse utilizando el patrón Repository para desacoplar la base de datos de la lógica de negocio expuesta en controladores de FastAPI.
* **RNF-02: Caché Persistente en Contenedores**: El despliegue en Docker Compose debe incluir volúmenes persistentes dedicados a almacenar la caché del motor OCR y los binarios del navegador de Playwright para evitar descargas repetidas y acelerar el tiempo de reinicio de la aplicación a milisegundos.
* **RNF-03: Robustez ante Fallos de Red**: La descarga e instalación de Playwright Firefox en Docker debe ejecutarse en un hilo secundario asíncrono al iniciar la aplicación, impidiendo bloqueos del puerto `8000` y previniendo errores de timeout en el frontend.
* **RNF-04: Seguridad y Protección CORS**: La API REST debe exponer políticas CORS estrictas que validen el acceso solo desde orígenes permitidos.
* **RNF-05: Interfaz de Usuario Premium**: El frontend debe estar diseñado en React utilizando una estética de Dark Mode y glassmorphism, tipografía moderna (Outfit/Inter) y micro-animaciones dinámicas para brindar una excelente experiencia de usuario.

---

## 1. Arquitectura de Software e Interacción de Capas

El sistema implementa una **Arquitectura en Capas (N-Tier Architecture)** dividida en tres módulos principales orquestados mediante Docker:

![Captura de búsqueda exitosa](./Arquitectura.drawio.svg)

### Descripción Detallada del Flujo de Datos
1. **Petición del Cliente**: El administrador carga una imagen o PDF a través del Frontend React. La petición se envía a través de Axios (inyectando automáticamente el Token JWT en la cabecera `Authorization: Bearer <token>`).
2. **Capa de Controladores (`app/api/`)**: `invoices.py` intercepta la petición, valida la estructura del archivo y delega el flujo de negocio al servicio de facturas (`invoice_service`).
3. **Procesamiento de Imagen (`cv_service.py`)**: Si el archivo es un PDF, se extrae la primera página como imagen (`pdf2image`). Posteriormente se le aplica escala de grises, reducción de ruido gaussiana y binarización para optimizar la legibilidad del texto.
4. **Reconocimiento Óptico y Parseo (`ocr_service.py`)**: `EasyOCR` digitaliza el texto. El sistema ejecuta una serie de expresiones regulares y limpiadores decimales para estructurar los campos y resolver colisiones en la base de datos (por ejemplo, normalizando "FAC 0001" a "FAC-0001").
5. **Validación Contable y Persistencia**: `invoice_service` realiza las validaciones lógicas (cuadre matemático de importes y NIT). Inserta los datos en las tablas `invoices`, `providers` y `process_logs` mediante la sesión de base de datos provista por SQLAlchemy.
6. **Ejecución de RPA (`rpa_service.py`)**: Si la factura está en estado `Procesado`, la capa de negocio puede invocar al bot de Playwright que simula el ingreso en un ERP local completando de forma automatizada un formulario y capturando la referencia de éxito.

---

## 2. Estructura de Directorios del Proyecto

```text
Practica 3/
├── docker-compose.yml       # Orquestador de contenedores (Base de datos, Backend y Frontend)
├── .gitignore               # Archivos excluidos de Git (incluye cachés y .env)
├── .env                     # Enlace simbólico hacia backend/.env para Docker Compose
├── db/
│   └── init.sql             # Script SQL para inicializar el esquema de tablas y enums
├── docs/
│   ├── Manual Tecnico.md    # Este documento
│   └── Manual Usuario.md    # Manual de instalación y operación de usuario
├── frontend/
│   ├── Dockerfile           # Construcción de la imagen frontend (Compilación y Nginx)
│   ├── nginx.conf           # Configuración de Nginx para servir el SPA React
│   ├── package.json         # Dependencias de npm
│   └── src/
│       ├── services/
│       │   └── api.js       # Cliente Axios con interceptor de JWT
│       ├── components/
│       │   └── InvoiceTable.jsx # Tabla interactiva de facturas con columnas de Subtotal e Impuestos, CRUD y RPA
│       └── App.jsx          # Componente raíz con enrutamiento
└── backend/
    ├── Dockerfile           # Construcción del Backend Python-Slim con libs gráficas y runtime de navegadores
    ├── requirements.txt     # Librerías de Python (FastAPI, EasyOCR, PyTorch, Playwright)
    ├── .env                 # Variables de entorno y llaves secretas del backend
    └── app/
        ├── main.py          # Arranque de la app FastAPI, endpoints de simulación ERP y arranque asíncrono de Playwright
        ├── core/
        │   ├── config.py    # Carga de variables de entorno mediante Pydantic Settings
        │   └── database.py  # Conexión SQLAlchemy y pool de sesiones
        ├── models/
        │   └── schema.py    # Definición de tablas y tipos de SQLAlchemy
        ├── api/
        │   ├── auth.py      # Autenticación, registro e inyección de usuario JWT
        │   ├── invoices.py  # Endpoints CRUD de carga, status y RPA
        │   └── schemas/
        │       └── invoice.py # Esquemas Pydantic para validación de entrada/salida
        ├── repositories/
        │   └── invoice_repository.py # Repositorio para transacciones de Invoice y Logs
        └── services/
            ├── cv_service.py   # Preprocesamiento de imágenes con OpenCV
            ├── ocr_service.py  # Reconocimiento óptico de texto con EasyOCR y parseador regex
            ├── rpa_service.py  # Robot Playwright Firefox para llenado de ERP
            └── email_service.py # Envío de reportes por SMTP
```

---

## 3. Modelo de Datos (Base de Datos)

El motor relacional (PostgreSQL) define una estructura modular con tres tablas principales y un tipo enumerado (`invoice_status`) en `db/init.sql`:

```sql
-- Definición del Enum de Estados
CREATE TYPE invoice_status AS ENUM ('Pendiente', 'Procesado', 'Rechazado', 'Error');

-- Tabla de Catálogo de Proveedores
CREATE TABLE providers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    nit VARCHAR(50) UNIQUE NOT NULL,
    contact_email VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla de Facturas
CREATE TABLE invoices (
    id SERIAL PRIMARY KEY,
    invoice_number VARCHAR(100) UNIQUE NOT NULL,
    issue_date DATE NOT NULL,
    extracted_provider_name VARCHAR(255),
    extracted_nit VARCHAR(50),
    subtotal NUMERIC(12, 2) NOT NULL DEFAULT 0.00,
    taxes NUMERIC(12, 2) NOT NULL DEFAULT 0.00,
    total NUMERIC(12, 2) NOT NULL DEFAULT 0.00,
    file_path VARCHAR(512),
    status invoice_status NOT NULL DEFAULT 'Pendiente',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    provider_id INTEGER REFERENCES providers(id) ON DELETE SET NULL
);

-- Tabla de Bitácora de Auditoría
CREATE TABLE process_logs (
    id SERIAL PRIMARY KEY,
    invoice_id INTEGER REFERENCES invoices(id) ON DELETE CASCADE,
    status invoice_status NOT NULL,
    result_message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Atributos y Relaciones
* **`invoices` -> `providers`**: Relación de muchos a uno (`provider_id` FK). Permite asociar automáticamente la factura al catálogo de proveedores si el NIT extraído del OCR coincide con un proveedor registrado.
* **`process_logs` -> `invoices`**: Relación de muchos a uno (`invoice_id` FK con borrado en cascada `ON DELETE CASCADE`). Almacena el historial contable de validación automática, errores y ejecuciones de RPA asociadas.

---

## 4. API REST Expuesta

La API expone los servicios bajo `http://<IP_MAQUINA>:8000` con autenticación mediante JWT Bearer token:

### A. Autenticación e Inicio de Sesión
#### `POST /api/auth/token`
* **Formulario de Entrada (`x-www-form-urlencoded`)**:
  ```json
  {
    "username": "admin",
    "password": "adminpassword"
  }
  ```
* **Respuesta Exitosa (200 OK)**:
  ```json
  {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "token_type": "bearer"
  }
  ```

---

### B. Gestión de Facturas
#### `POST /api/invoices/upload`
* **Entrada (`multipart/form-data`)**: `file` (archivo de imagen o PDF).
* **Respuesta Exitosa (200 OK)**:
  ```json
  {
    "id": 1,
    "invoice_number": "FAC-00008",
    "issue_date": "2026-06-19",
    "subtotal": 1160.32,
    "taxes": 139.24,
    "total": 1299.56,
    "extracted_provider_name": "Distribuciones Maestre S.Com",
    "extracted_nit": "3940360-9",
    "status": "Procesado",
    "file_path": "/app/backend/uploads/processed/unique_name.png"
  }
  ```

#### `PATCH /api/invoices/{invoice_id}/status`
* **Cuerpo de Entrada (`application/json`)**:
  ```json
  {
    "status": "Procesado"
  }
  ```
* **Respuesta Exitosa (200 OK)**: Retorna los metadatos actualizados de la factura.

#### `POST /api/invoices/{invoice_id}/run-rpa`
* **Respuesta Exitosa (200 OK)**:
  ```json
  {
    "id": 1,
    "invoice_number": "FAC-00008",
    "status": "Procesado",
    "message": "Datos de factura subidos correctamente al ERP mediante Playwright. Ref: TX-RPA-A4B7D2"
  }
  ```
* **Respuesta Errónea (400 Bad Request)**: Si la factura no está en estado `Procesado`.
* **Respuesta Errónea (500 Internal Server Error)**: Si la ejecución del bot de Playwright Firefox falla por inconsistencias de carga.

---

## 5. Algoritmos Clave e Implementación en Código

### A. Preprocesamiento de Imagen con OpenCV (`cv_service.py`)
```python
import cv2
import numpy as np

def preprocess_document(file_path: str, output_dir: str) -> str:
    # 1. Leer imagen en escala de grises
    img = cv2.imread(file_path, cv2.IMREAD_GRAYSCALE)
    
    # 2. Aplicar desenfoque gaussiano suave para mitigar ruido térmico/granular
    blurred = cv2.GaussianBlur(img, (3, 3), 0)
    
    # 3. Binarización umbralizada mediante el método adaptativo de Otsu
    _, threshed = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    output_path = f"{output_dir}/cleaned_{np.random.randint(10000)}.png"
    cv2.imwrite(output_path, threshed)
    return output_path
```

### B. Extracción OCR e Identificación de Montos (`ocr_service.py`)
```python
import re

def parse_invoice_data(text: str) -> dict:
    # NIT guatemalteco: busca la etiqueta NIT seguida por dígitos y dígito verificador
    nit_match = re.search(r'(?i)(?:nit|rut|nt|n1t|ni7|n\.i\.t\.)[\s\.:-]*(\d{6,8})[\s-]?([0-9Kk])\b', text)
    nit = f"{nit_match.group(1)}-{nit_match.group(2)}" if nit_match else None

    # Monto Total: evita coincidir con "Subtotal" al aplicar límites de palabra estricta \b
    total_match = re.search(r'(?i)\b(?:total|toial|totai|t0tal)\b[:;\s]*Q?\s*((?:\d{1,3}(?:[.,]\d{3})+|\d+)[.,]\d{2})', text)
    total = clean_amount(total_match.group(1)) if total_match else 0.0

    # Impuestos (IVA 12%): omite de forma segura el porcentaje opcional y extrae el monto contable
    taxes_match = re.search(r'(?i)\b(?:iva|impuesto|impuestos|taxes|tax)\b(?:\s*\(?\d+\s*%\)?|\s*\(\d+\)?|\s+12\b)?[:;\s\-]*Q?\s*((?:\d{1,3}(?:[.,]\d{3})+|\d+)[.,]\d{2})', text)
    taxes = clean_amount(taxes_match.group(1)) if taxes_match else 0.0

    return {"nit": nit, "total": total, "taxes": taxes}
```

### C. Automatización RPA con Playwright Firefox (`rpa_service.py`)
```python
from playwright.sync_api import sync_playwright

def upload_invoice_to_erp(invoice_data: dict) -> dict:
    with sync_playwright() as p:
        # Lanzamiento síncrono del navegador Firefox (robusto y optimizado para Docker slim)
        browser = p.firefox.launch(headless=True)
        page = browser.new_page()
        
        page.goto("http://localhost:8000/rpa-test-form")
        
        # Completado del formulario contable simulado
        page.fill("#nit-field", invoice_data.get("nit"))
        page.fill("#invoice-number-field", invoice_data.get("invoice_number"))
        page.fill("#total-field", str(invoice_data.get("total")))
        
        page.click("#submit-button")
        page.wait_for_timeout(500) # Esperar a que procese la simulación
        
        browser.close()
        return {"success": True, "rpa_status": "completed"}
```

---

## 6. Resolución de Problemas y Diagnósticos (Troubleshooting)

### 1. Error de Playwright: `Host system verification failed` / Dependencias de Firefox Faltantes
* **Causa**: Firefox requiere librerías GTK y de sistema de renderizado que no vienen por defecto en imágenes Docker slim de Python.
* **Solución**: Asegurarse de que el [Dockerfile](file:///home/engel/Escritorio/Github/-IA1-_VACASJUN2026_EngelEmilioCocRaxjal_202200314/Practica%203/backend/Dockerfile) incluya las siguientes dependencias de renderizado en la capa de instalación de paquetes de Debian/Ubuntu:
  ```bash
  apt-get install -y libxfixes3 libxcursor1 libgtk-3-0 libpangocairo-1.0-0 libcairo-gobject2 libgdk-pixbuf-2.0-0 libdbus-glib-1-2 libxt6
  ```

### 2. Bloqueo de Puerto `8000` en el Arranque (Uvicorn)
* **Causa**: Al ejecutar `playwright install` dentro del hilo principal de FastAPI al arrancar, el servidor no puede abrir el puerto `8000` hasta terminar la descarga, provocando errores de `Network Error` en el frontend.
* **Solución**: La descarga de Playwright se desacopló en un hilo secundario en `app/main.py` mediante:
  ```python
  threading.Thread(target=install_playwright_firefox, daemon=True).start()
  ```

### 3. Error de Descarga DNS `EAI_AGAIN` durante la Compilación en Redes Restringidas
* **Causa**: Ejecutar `playwright install` en la etapa de `docker build` falla en entornos aislados o sin resolución DNS directa.
* **Solución**: Retirar la descarga del navegador de la etapa de construcción de la imagen y realizar la descarga de forma dinámica al arrancar el contenedor en caliente, persistiendo la carpeta de instalación mediante volúmenes en `docker-compose.yml`.

### 4. La aplicación se queda cargando infinitamente al intentar ingresar o realizar login
* **Causa 1: Bloqueo de puertos a nivel de sistema operativo (Firewall UFW)**
  * Por defecto, muchas distribuciones de Linux bloquean las conexiones entrantes a puertos no estándar. Si el puerto `3001` (frontend) está accesible pero el puerto `8000` (backend) está bloqueado, el navegador del cliente podrá descargar la aplicación React pero no podrá comunicarse con la API de FastAPI, resultando en un cuelgue infinito durante la petición de login.
  * **Solución**: Abrir ambos puertos TCP en la máquina virtual:
    ```bash
    sudo ufw allow 3001/tcp
    sudo ufw allow 8000/tcp
    sudo ufw reload
    ```

* **Causa 2: Reglas de Red del Proveedor Cloud (Security Groups)**
  * Proveedores como AWS, Azure, Google Cloud o DigitalOcean requieren configurar explícitamente reglas de entrada (inbound rules) en sus respectivas consolas web.
  * **Solución**: Agregar una regla de entrada en el grupo de seguridad (Security Group) de la máquina virtual que permita tráfico TCP entrante en los puertos `3001` y `8000` para cualquier IP (`0.0.0.0/0`) o el rango específico deseado.

* **Causa 3: Configuración incorrecta de la variable de entorno `VITE_API_URL` en compilación**
  * La URL de la API se compila dentro de los archivos estáticos de React al construir el contenedor de frontend. Si se levanta el proyecto sin antes establecer el valor correcto en el archivo `.env` en la raíz del proyecto, el frontend intentará conectarse a `localhost` o a una IP obsoleta.
  * **Solución**:
    1. Asegurar que el archivo `.env` en la raíz de la VM tenga la línea correspondiente con la IP pública de la máquina virtual:
       ```env
       VITE_API_URL=http://<IP_PUBLICA_DE_TU_VM>:8000
       ```
    2. Recompilar los contenedores para forzar a Vite a usar la nueva IP en el empaquetado:
       ```bash
       docker compose down
       docker compose up --build -d
       ```

* **Causa 4: Conflicto de CORS y Credenciales en FastAPI**
  * Si se utiliza `allow_credentials=True` en la configuración de CORS de FastAPI junto con un comodín de orígenes `allow_origins=["*"]`, Starlette lanza un error fatal en el arranque (`RuntimeError`), causando que el contenedor del backend falle y quede en un ciclo infinito de reinicios.
  * **Solución**: Asegurarse de tener `allow_credentials=False` si se usa `allow_origins=["*"]`, dado que el login y autenticación se realiza inyectando el token JWT manualmente en la cabecera `Authorization` de Axios y no requiere cookies automáticas. (Solucionado en la base de código actual).

