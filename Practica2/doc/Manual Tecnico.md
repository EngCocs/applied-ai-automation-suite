# Manual Técnico - SmartBot (Práctica 2)

Este documento describe la arquitectura, diseño técnico y modelo de datos del sistema **SmartBot**, una aplicación web administrativa para la gestión de preguntas frecuentes (FAQs) integrada con un bot de Telegram.


## Requerimientos del Sistema

### Requerimientos Funcionales (RF)
* **RF-01: Gestión de Autenticación:** El sistema debe restringir el acceso al panel administrativo web únicamente a usuarios autenticados mediante credenciales válidas (`username` y `password`).
* **RF-02: Cierre de Sesión Seguro:** El panel administrativo debe proveer un mecanismo explícito para destruir el token o sesión activa del administrador, garantizando la protección de la interfaz tras su uso.
* **RF-03: CRUD de Categorías de Conocimiento:** El administrador debe ser capaz de crear, listar, actualizar el nombre y eliminar categorías lógicas para organizar el catálogo de información en el sistema.
* **RF-04: CRUD de Preguntas Frecuentes (FAQs):** El sistema debe permitir la gestión completa (creación, lectura, edición y eliminación) de pares de preguntas y respuestas, asociándolas obligatoriamente a una categoría existente.
* **RF-05: Configuración Dinámica del Sistema:** El panel administrativo debe incluir una interfaz para almacenar, consultar y actualizar parámetros de configuración global del bot, específicamente el ID del grupo o chat de Telegram, persistiendo los datos de forma permanente.
* **RF-06: Procesamiento e Interrogación Automática (Bot):** El bot de Telegram debe ser capaz de escuchar consultas de usuarios finales en tiempo real mediante un ciclo de *polling* manual (peticiones HTTP puras sin librerías de terceros), operando tanto en chats privados como en grupos.
* **RF-07: Normalización Inteligente de Consultas:** El componente del bot debe normalizar las consultas recibidas (eliminando tildes, convirtiendo a minúsculas y omitiendo signos de interrogación) para compararlas en memoria con el catálogo de FAQs, garantizando respuestas correctas ante variaciones de escritura del usuario.
* **RF-08: Registro de Auditoría y Logs:** El sistema debe registrar automáticamente en la base de datos un historial de las consultas atendidas, almacenando el identificador del usuario de Telegram, el texto enviado por el usuario y la respuesta emitida por el sistema.

### Requerimientos No Funcionales (RNF)
* **RNF-01: Arquitectura y Mantenibilidad:** El backend debe estructurarse bajo el patrón de arquitectura en tres capas (Controlador, Servicio, Repositorio), garantizando el desacoplamiento de la lógica de acceso a datos, las reglas de negocio y las rutas de la API.
* **RNF-02: Portabilidad y Despliegue:** Todos los servicios que componen el ecosistema (Frontend en React, Backend en Flask y Base de Datos en PostgreSQL) deben estar completamente contenerizados y orquestados mediante Docker Compose, permitiendo el despliegue idéntico en cualquier entorno compatible.
* **RNF-03: Rendimiento y Eficiencia de Búsqueda:** La búsqueda de coincidencias de texto debe ejecutarse procesando el catálogo de conocimientos directamente en la memoria del backend en Python, minimizando el impacto y la latencia en el servidor de base de datos relacional.
* **RNF-04: Seguridad en Orígenes Cruzados (CORS):** La API REST debe implementar políticas de CORS (Cross-Origin Resource Sharing) explícitas para restringir y validar que únicamente las peticiones provenientes del origen autorizado del frontend sean procesadas con éxito.
* **RNF-05: Usabilidad de la Interfaz:** El panel administrativo web debe presentar una interfaz limpia, responsiva y organizada por pestañas operacionales (Tabs), reduciendo la curva de aprendizaje del usuario administrador al centralizar los formularios y las tablas en una sola vista.
* **RNF-06: Persistencia e Integridad de Datos:** El almacenamiento del sistema debe delegarse en un motor de base de datos relacional (PostgreSQL) robusto, garantizando la integridad referencial (como la eliminación en cascada de FAQs al remover una categoría) y la permanencia de las configuraciones del sistema.

## 1. Arquitectura Implementada

El proyecto sigue una **Arquitectura de Software en Capas (3-Tier Architecture)**, lo cual permite separar las responsabilidades de almacenamiento, procesamiento lógico y exposición de interfaces.


![Captura de búsqueda exitosa](/Practica2/doc/img/ArquitecturaP.png)

### Capas del Backend
1. **Controlador (`controllers/`):** Define las rutas del Flask Blueprint. Es responsable de capturar las peticiones HTTP, extraer los parámetros y el JSON de entrada, transferir la llamada al servicio y retornar las respuestas formateadas en JSON con su respectivo código de estado HTTP.
2. **Servicio (`services/`):** Alberga la lógica de negocio y las validaciones de los datos de entrada (campos obligatorios). Determina el éxito o fracaso y formatea las respuestas con la estructura uniforme: `{"status": "success", "data": ...}` o `{"status": "error", "message": ...}`.
3. **Repositorio (`repositories/`):** Capa encargada de la comunicación directa con PostgreSQL utilizando `psycopg2`. Diseñado bajo parámetros de consultas preparadas (`%s`) para mitigar riesgos de inyección SQL. Administra transacciones (`commit`/`rollback`) y cursores.

### Bot de Telegram Integrado
* El bot se ejecuta en un **hilo secundario (background thread)** iniciado al despegar la aplicación Flask.
* Implementa un **Polling Manual asíncrono** consultando periódicamente el endpoint `getUpdates` de Telegram sin usar dependencias pesadas como `python-telegram-bot`, procesando de forma concurrente las entradas de los usuarios.

---

## 2. Estructura del Proyecto

```text
Practica2/
├── .env                  # Configuración y variables de entorno del sistema
├── .gitignore            # Reglas de exclusión de Git
├── docker-compose.yml    # Definición de servicios Dockerizado
├── database/
│   └── init.sql          # Script de definición de base de datos y datos semilla
├── doc/
│   ├── Manual Tecnico.md # Este documento
│   └── Manual Usuario.md # Guía para el usuario final e instalación
├── frontend/
│   ├── Dockerfile        # Receta de construcción para el servidor SPA
│   ├── package.json      # Definición de scripts y dependencias node
│   ├── vite.config.js    # Ajustes del compilador de Vite
│   ├── index.html        # Plantilla principal HTML5
│   └── src/
│       ├── api.js        # Cliente HTTP con inserción automática del Bearer Token
│       ├── App.jsx       # Enrutamiento condicional (Auth/Dashboard)
│       ├── main.jsx      # Punto de montaje de React
│       ├── index.css     # Estilos y reseteo básico de interfaz
│       └── components/
│           ├── Login.jsx     # Vista del formulario de Login
│           └── Dashboard.jsx # Panel administrativo de categorías, FAQs y ajustes
└── backend/
    ├── Dockerfile        # Receta de construcción para la API de Flask
    ├── main.py           # Punto de inicio del backend, registro de CORS y carga del bot
    ├── requirements.txt  # Librerías de Python requeridas
    ├── config/
    │   └── db.py         # Conector psycopg2 para PostgreSQL
    ├── controllers/
    │   ├── admin_controller.py # Endpoints CRUD de FAQs, categorías y configuraciones
    │   ├── auth_controller.py  # Endpoints de login administrativo
    │   └── bot_controller.py   # Controladores del Polling Manual del Bot
    ├── repositories/
    │   ├── admin_repository.py # Consultas SQL para FAQs y categorías
    │   ├── auth_repository.py  # Consulta SQL para verificar usuarios administradores
    │   └── bot_repository.py   # Consulta SQL para FAQs y registro de interacciones
    └── services/
        ├── admin_service.py # Validaciones y estructura para FAQs y categorías
        ├── auth_service.py  # Lógica de validación de contraseñas de administrador
        └── bot_service.py   # Lógica de limpieza, normalización y búsqueda en memoria
```

---

## 3. Tecnologías Utilizadas

* **Base de Datos:** PostgreSQL 15 (Imagen Oficial de Alpine).
* **Backend:** Python 3.11-slim, Flask 3.0.2, psycopg2-binary 2.9.9 (Conector PostgreSQL), requests (Consumo de API de Telegram) y Flask-CORS (Habilitación de CORS).
* **Frontend:** React 18 (Compilado sobre Vite), SPA nativa usando Hooks (`useState`, `useEffect`) y estilos inline CSS para renderizado veloz.
* **Despliegue:** Docker y Docker Compose para el aislamiento de servicios.

---

## 4. Modelo de Datos

El motor relacional contiene 5 entidades principales definidas en `database/init.sql`:

![Captura de búsqueda exitosa](/Practica2/doc/img/Er.png)

* **`categories`:** Catálogo que agrupa temáticamente las preguntas.
* **`faqs`:** Almacena la pregunta y respuesta del catálogo de soporte. Cuenta con un borrado en cascada ligado a la categoría.
* **`admin_users`:** Registra las credenciales del panel administrativo.
* **`query_logs`:** Tabla de auditoría interna que almacena qué usuario del Bot preguntó qué texto y qué respuesta le fue devuelta.
* **`settings`:** Almacena valores clave-valor configurables para el sistema (por ejemplo, el ID del grupo de Telegram).

---

## 5. API REST

La API se expone en `http://localhost:8000` con CORS habilitado para el puerto del frontend.

| Método | Endpoint | Descripción | Requiere Token |
| :--- | :--- | :--- | :--- |
| **GET** | `/api/health` | Verifica estado de la API y de conexión a PostgreSQL. | No |
| **POST** | `/api/login` | Recibe credenciales. Retorna token si es exitoso. | No |
| **GET** | `/api/categories` | Obtiene el listado completo de categorías ordenadas por ID. | Sí (Bearer) |
| **POST** | `/api/categories` | Crea una nueva categoría. | Sí (Bearer) |
| **PUT** | `/api/categories/<id>` | Actualiza el nombre de la categoría `<id>`. | Sí (Bearer) |
| **DELETE** | `/api/categories/<id>` | Elimina la categoría `<id>` (en cascada elimina sus FAQs). | Sí (Bearer) |
| **GET** | `/api/faqs` | Obtiene todas las preguntas frecuentes guardadas. | Sí (Bearer) |
| **POST** | `/api/faqs` | Añade una pregunta frecuente asociada a un `category_id`. | Sí (Bearer) |
| **PUT** | `/api/faqs/<id>` | Modifica los datos de la FAQ `<id>`. | Sí (Bearer) |
| **DELETE** | `/api/faqs/<id>` | Elimina una FAQ específica. | Sí (Bearer) |
| **GET** | `/api/settings/telegram_group` | Obtiene la configuración del grupo de notificaciones de Telegram. | Sí (Bearer) |
| **PUT** | `/api/settings/telegram_group` | Guarda/Actualiza la configuración del grupo de notificaciones. | Sí (Bearer) |

---

## 6. Configuración de Docker Compose

El archivo `docker-compose.yml` automatiza la red y el levantamiento de 3 contenedores:
1. **`db` (smartbot_db):** Expone internamente el puerto `5432` y mapea hacia el host el puerto `5434`. Persiste datos en el volumen `postgres_data`. Carga `./database/init.sql` para inicializar el esquema.
2. **`backend` (smartbot_api):** Construido desde `./backend`. Lee las variables de entorno de `.env`. Expone el puerto `8000:8000`. Depende directamente de la base de datos `db`.
3. **`frontend` (smartbot_web):** Construido desde `./frontend`. Expone el puerto `5174:5173`. Corre el servidor de desarrollo de Vite con soporte para conexiones externas (`--host`).


---

## 7. Posibles Mejoras Futuras

1. **Implementación de JWT Real:** Sustituir el token plano por un token JWT (JSON Web Tokens) firmado digitalmente con clave secreta y tiempo de expiración.
2. **Seguridad en Contraseñas:** Integrar algoritmos de derivación de claves (como `bcrypt` o `argon2`) para cifrar los hashes en `admin_users` en lugar de texto directo.
3. **Webhooks para Telegram:** Para producción, migrar del ciclo de Polling manual al uso de Telegram Webhooks para una respuesta en tiempo real basada en eventos.
4. **Relación Avanzada de Búsqueda:** Implementar búsquedas semánticas o integración con Elasticsearch/PostgreSQL Full-Text Search para consultas más inteligentes de los usuarios en el bot.
