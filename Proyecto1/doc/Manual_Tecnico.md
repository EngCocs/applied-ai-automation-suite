# Manual Técnico  - Doctor Byte

Doctor Byte es un sistema experto de diagnóstico técnico de computadoras de grado industrial. Está diseñado bajo una arquitectura cliente-servidor desacoplada que integra un motor de inferencia lógica basado en lógica de primer orden (SWI-Prolog) con un backend robusto en Python (Flask) y un frontend moderno en React (Vite).



## 1. Estructura de Directorios del Proyecto

El proyecto se organiza bajo la siguiente estructura modular:

```text
Proyecto1/
├── backend/
│   ├── app.py                      # Punto de entrada de la aplicación Flask
│   ├── config.py                   # Carga de variables de entorno y constantes
│   ├── requirements.txt            # Dependencias del backend
│   ├── controllers/
│   │   ├── __init__.py
│   │   ├── config_controller.py     # Controlador para la configuración del bot
│   │   ├── diagnostico_controller.py# Controlador para procesamiento de inferencias
│   │   ├── historial_controller.py  # Controlador para el CRUD del historial
│   │   └── kb_controller.py         # Controlador para el CRUD de base de conocimiento y reglas
│   ├── services/
│   │   ├── __init__.py
│   │   ├── historial_service.py     # Lógica de persistencia en historial.json
│   │   ├── prolog_service.py        # Adaptador PySWIP e interacción con Prolog
│   │   └── telegram_service.py      # Servicio asíncrono y polling dinámico del bot
│   ├── data/
│   │   ├── config.json              # Configuración persistente del bot
│   │   └── historial.json           # Registro histórico de diagnósticos realizados
│   └── knowledge_base/
│       └── doctor_byte.pl           # Base de conocimiento lógica (sintomas, fallas, reglas)
├── frontend/
│   ├── package.json
│   ├── vite.config.js
│   ├── index.html
│   └── src/
│       ├── api.js                   # Módulo HTTP fetch centralizado
│       ├── App.jsx                  # Componente raíz
│       ├── main.jsx                 # Punto de entrada React
│       ├── index.css                # Estilos globales y variables de color dark-mode
│       └── components/
│           └── Dashboard.jsx        # Panel de administración interactivo (5 pestañas)
└── doc/
    ├── Manual_Usuario.md            # Manual destinado al usuario final
    └── Manual_Tecnico.md            # Este documento
```

---

## 2. Arquitectura General y Flujo de Datos

El sistema implementa dos enfoques arquitectónicos diferenciados y adaptados para cada extremo de la aplicación, garantizando una separación clara de responsabilidades, alta mantenibilidad y escalabilidad:

### Diagrama de Arquitectura de Bloques 

> ![Interfaz de Diagnóstico de Doctor Byte](./DiagramaArquitectura.png)

### Backend: Arquitectura en Capas (Layered Architecture)
El backend desarrollado en **Python con Flask** se rige estrictamente por una **Arquitectura en Capas**, donde cada nivel tiene una responsabilidad única y se comunica solo con sus niveles inferiores directos:
1. **Capa de Controladores (Controller Layer):** Ubicada en la carpeta `controllers/`. Actúa como el punto de entrada de la aplicación. Se encarga de definir los endpoints de la API REST, recibir y sanitizar los parámetros de las solicitudes HTTP, y estructurar las respuestas en formato JSON.
2. **Capa de Servicios (Service Layer):** Ubicada en la carpeta `services/`. Contiene toda la lógica de negocio y las reglas de integración. Aquí se administran las consultas y mutaciones enviadas al motor Prolog (`prolog_service.py`), el procesamiento asíncrono en segundo plano del bot de Telegram (`telegram_service.py`), y la manipulación estructurada de la persistencia de datos.
3. **Capa de Datos y Base de Conocimiento (Data & Knowledge Layer):** Ubicada en `knowledge_base/` y `data/`. Comprende las estructuras de almacenamiento físico: la base de conocimiento lógica escrita en Prolog (`doctor_byte.pl`) y los archivos planos persistidos en formato JSON (`historial.json`, `config.json`).

### Frontend: Arquitectura Basada en Componentes (Component-Based Architecture)
El frontend desarrollado en **React (Vite)** utiliza una **Arquitectura Basada en Componentes** combinada con una estructura cliente modular y desacoplada:
1. **Componentes Autónomos y Reutilizables (UI Component Layer):** El diseño se organiza en componentes visuales modulares y encapsulados. El `Dashboard.jsx` actúa como el componente contenedor principal que gestiona vistas específicas y pestañas (Diagnóstico, Historial, Base de Conocimiento, Gestión de Reglas, Configuración).
2. **Capa de Servicios de API (API Layer):** Centralizada en `src/api.js`. Esta capa encapsula y abstrae todas las llamadas HTTP (`fetch`) hacia el backend, aislando la lógica de comunicación de red de los componentes de la interfaz.
3. **Capa de Estado Local y Ciclo de Vida (State Layer):** Utiliza hooks de React (`useState`, `useEffect`) para modelar y propagar reactivamente los datos cargados desde el backend, asegurando una experiencia interactiva fluida de tipo Single Page Application (SPA).

---

## 3. Motor Lógico (SWI-Prolog)

Ubicado en `backend/knowledge_base/doctor_byte.pl`. Implementa directivas dinámicas y de discontinuidad para la inserción, modificación y eliminación física de hechos y reglas en caliente.

### Hechos Dinámicos Base:
- `sintoma(Nombre).`
- `falla(Nombre, ListaSintomas).`
- `recomendacion(Nombre, Texto).`
- `regla_usuario(Nombre, ListaSintomas, Recomendacion).`

### Declaración en Prolog:
```prolog
:- dynamic sintoma/1.
:- dynamic falla/2.
:- dynamic recomendacion/2.
:- dynamic regla_usuario/3.

:- discontiguous sintoma/1.
:- discontiguous falla/2.
:- discontiguous recomendacion/2.
:- discontiguous regla_usuario/3.
```

### Reglas de Inferencia Funcionales (14 Reglas):
1.  **`subconjunto/2` (2 cláusulas):** Verifica recursivamente si todos los elementos de una lista están presentes en otra (utilizada para coincidencia de síntomas).
    ```prolog
    subconjunto([], _).
    subconjunto([H|T], Lista) :- member(H, Lista), subconjunto(T, Lista).
    ```
2.  **`contar_coincidencias/3` (2 cláusulas):** Cuenta la cantidad de síntomas compartidos entre una falla y los ingresados por el usuario.
    ```prolog
    contar_coincidencias([], _, 0).
    contar_coincidencias([H|T], Lista, Cant) :-
        member(H, Lista),
        !,
        contar_coincidencias(T, Lista, SubCant),
        Cant is SubCant + 1.
    contar_coincidencias([_|T], Lista, Cant) :-
        contar_coincidencias(T, Lista, Cant).
    ```
3.  **`mejor_falla/3`:** Determina la falla con el mayor número de coincidencias mediante la evaluación de la lista de fallas (estrategia de "mejor ajuste" o "Best Fit").
4.  **`diagnosticar/3` (Cláusula Reglas de Usuario):** Prioriza la evaluación de reglas definidas por el administrador antes de pasar a la base estándar de hechos.
    ```prolog
    diagnosticar(SintomasUsuario, Falla, Recomendacion) :-
        regla_usuario(Falla, SintomasFalla, Recomendacion),
        subconjunto(SintomasFalla, SintomasUsuario),
        Falla \= dummy_regla,
        !.
    ```
5.  **`diagnosticar/3` (Cláusula Coincidencia Exacta):** Evalúa si los síntomas de una falla base son subconjunto de los reportados por el usuario.
6.  **`diagnosticar/3` (Cláusula Coincidencia Parcial):** Aplica la heurística de mejor ajuste si no hay coincidencia exacta de síntomas.
7.  **`diagnosticar/3` (Cláusula Fallback):** Retorna `sin_diagnostico` con advertencias.
8.  **`todos_diagnosticos/2`:** Listado de todas las fallas con al menos una coincidencia mediante el uso de `findall/3`.
9.  **`es_sintoma_valido/1`:** Valida la existencia de un síntoma en la base de hechos.
10. **`es_falla_valida/1`:** Valida la existencia de una falla en la base de hechos.
11. **`falla_sintomas/2`:** Recupera los síntomas de una falla dada.
12. **`falla_critica/1`:** Regla deductiva que cataloga una falla como crítica si posee 4 o más síntomas asociados.
13. **`sintomas_de_falla_cant/2`:** Cuenta y unifica el número total de síntomas de una falla utilizando `length/2`.
14. **`diagnostico_alternativo/3`:** Evalúa y unifica fallas que comparten síntomas a partir de `todos_diagnosticos/2`.

---

## 4. Backend e Integración (Python - Flask)

### Conexión a Prolog (`pyswip`):
La API interactúa con el motor Prolog mediante el wrapper `pyswip`. El archivo `services/prolog_service.py` inicializa una instancia global:
```python
from pyswip import Prolog
_prolog = Prolog()
_prolog.consult('doctor_byte.pl')
```
Cada operación de escritura física del CRUD abre el archivo en modo `append` (`a`) o reescribe la base de datos de Prolog para mantener la sincronización física del archivo en disco y el estado lógico cargado en memoria de manera simultánea.

### Endpoints REST de la API:
*   **Diagnóstico:**
    *   `POST /api/diagnosticar` - Recibe síntomas y procesa la inferencia en Prolog.
    *   `GET /api/sintomas` - Obtiene síntomas activos de Prolog.
*   **Historial:**
    *   `GET /api/historial` - Carga el historial desde `data/historial.json`.
    *   `POST /api/historial` - Registra una nueva entrada de consulta.
    *   `PUT /api/historial/<id>` - Actualiza estado de "Pendiente" a "Resuelto".
    *   `DELETE /api/historial/<id>` - Elimina un registro del historial.
*   **Administración Base de Conocimiento y Reglas (`/api/kb`):**
    *   `GET /api/kb/falla` - Lista todas las fallas completas (con sus síntomas y recomendaciones).
    *   `POST /api/kb/sintoma` / `PUT /api/kb/sintoma/<nombre>` / `DELETE /api/kb/sintoma/<nombre>` - CRUD Síntomas.
    *   `POST /api/kb/falla` / `PUT /api/kb/falla/<nombre>` / `DELETE /api/kb/falla/<nombre>` - CRUD Fallas.
    *   `GET /api/kb/regla` / `POST /api/kb/regla` / `PUT /api/kb/regla/<nombre>` / `DELETE /api/kb/regla/<nombre>` - CRUD Reglas de Inferencia.
*   **Configuración:**
    *   `GET /api/config` - Retorna las variables dinámicas de bot y credenciales.
    *   `POST /api/config` - Modifica y persiste la configuración del bot en `data/config.json`.

---

## 5. Diseño de Base de Datos y Persistencia JSON

Para garantizar la persistencia de datos del historial de diagnóstico y los parámetros del bot de Telegram, se utilizan dos archivos de almacenamiento local plano estructurados en JSON:

### Estructura de `data/config.json`
Almacena el estado de encendido/apagado del bot de Telegram, el token de la API de Telegram, y los mensajes personalizados de bienvenida y despedida.
```json
{
  "bot_token": "TU_TELEGRAM_BOT_TOKEN_AQUI",
  "bot_activo": true,
  "mensaje_bienvenida": "¡Hola! Bienvenido al asistente Doctor Byte. ¿Qué síntomas presenta tu equipo?",
  "mensaje_despedida": "Espero haberte ayudado. Recuerda apagar y desconectar tu equipo antes de abrirlo."
}
```

### Estructura de `data/historial.json`
Almacena la bitácora de diagnósticos realizados por los usuarios y el bot. Permite medir estadísticas de frecuencia de fallas detectadas:
```json
[
  {
    "id": "1718228394-8291a2",
    "fecha": "2026-06-13T03:30:00-06:00",
    "sintomas": ["lentitud_extrema", "sobrecalentamiento"],
    "falla_detectada": "sobrecalentamiento_cpu",
    "recomendacion": "Limpiar el ventilador, aplicar pasta térmica nueva y verificar el correcto anclaje del disipador.",
    "origen": "Web",
    "estado": "Pendiente"
  }
]
```

---

## 6. Servicio de Bot de Telegram

Implementado en `services/telegram_service.py`. 
- **Hilo Secundario Daemon:** El bot se ejecuta de forma asíncrona usando la librería `threading.Thread(daemon=True)`. Esto evita el bloqueo de las peticiones HTTP principales de la API de Flask.
- **Polling Dinámico y Reactivo:** En cada ciclo del bucle `while True`, el servicio lee `data/config.json`. Si `bot_activo` es modificado a `False` en el panel de administración web, el hilo entra en un ciclo de suspensión pasiva de 5 segundos (`time.sleep(5)`) y omite por completo el consumo de la API de Telegram, reactivándose inmediatamente cuando se vuelve a configurar a `True`.
- **Integración con Prolog:** Cuando el usuario interactúa a través de Telegram, el bot realiza consultas directas sobre la base lógica del motor experto, aplicando las mismas prioridades de unificación (reglas de usuario primero, fallas base después).

---

## 7. Manejo de Errores y Robustez

El sistema implementa mecanismos específicos para la resiliencia técnica:
1. **Errores de PySWIP y SWI-Prolog:** Al manipular hechos de forma dinámica, se encapsulan las llamadas lógicas en bloques `try/except` de Python. Si Prolog lanza excepciones de sintaxis o de unificación, se capturan apropiadamente y el backend responde con códigos HTTP 400 (Bad Request) o 500 (Internal Server Error) detallando el fallo.
2. **Concurrencia en Archivos JSON:** Las lecturas y escrituras de `historial.json` y `config.json` se realizan mediante manejadores de contexto (`with open()`) de Python, asegurando el cierre automático del descriptor del archivo en caso de excepciones.
3. **Resiliencia ante Caídas del API de Telegram:** El bucle de polling del bot atrapa de forma genérica cualquier excepción de red (`requests.exceptions.RequestException`) o error de token inválido. En caso de error, el bot espera 10 segundos antes de reintentar, previniendo la caída del proceso principal del servidor Flask.

---

## 8. Instalación y Ejecución

### Requisitos del Sistema:
1. SWI-Prolog instalado y configurado en las variables de entorno del sistema (requerido por la biblioteca `pyswip`).
2. Python 3.8 o superior.
3. Node.js (V16+) y npm para el frontend.

### Ejecución del Backend:
```bash
cd backend
source venv/bin/activate
pip install -r requirements.txt
python app.py
```
*El servidor correrá en: `http://localhost:5000`*

### Ejecución del Frontend:
```bash
cd frontend
npm install
npm run dev
```
*El frontend correrá en: `http://localhost:5173` (o puerto disponible en Vite).*
