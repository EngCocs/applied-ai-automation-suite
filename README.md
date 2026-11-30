# Suite de Inteligencia Artificial Aplicada: Sistemas Expertos, OCR/RPA, Chatbots y Búsqueda en Grafos

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?style=flat-square&logo=flask&logoColor=white)
![SWI-Prolog](https://img.shields.io/badge/SWI--Prolog-8A2BE2?style=flat-square)
![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?style=flat-square&logo=opencv&logoColor=white)
![EasyOCR](https://img.shields.io/badge/EasyOCR-FF6F00?style=flat-square)
![Playwright](https://img.shields.io/badge/Playwright_RPA-2EAD33?style=flat-square&logo=playwright&logoColor=white)
![React](https://img.shields.io/badge/React_19-61DAFB?style=flat-square&logo=react&logoColor=black)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-06B6D4?style=flat-square&logo=tailwindcss&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white)

## Resumen ejecutivo

Colección modular de cinco soluciones full-stack de inteligencia artificial aplicada y automatización que abarca inferencia simbólica en Prolog, visión por computadora con OCR y RPA, bots conversacionales en Telegram y algoritmos clásicos de búsqueda en grafos, implementadas sobre arquitecturas en capas desacopladas y contenedorizadas.

## Índice de módulos y subproyectos

| Módulo | Descripción | Stack principal |
| :--- | :--- | :--- |
| [Doctor Byte — Sistema Experto](./Proyecto1) | Sistema experto de diagnóstico técnico de hardware/software con motor de inferencia SWI-Prolog (`pyswip`), CRUD dinámico de síntomas/reglas en caliente, dashboard analítico en React y bot de Telegram. | Python, Flask, SWI-Prolog (`pyswip`), React 19, Recharts, Telegram Bot API |
| [SmartInvoice — OCR, Visión y RPA](./Practica%203) | Plataforma inteligente de procesamiento y validación contable de facturas (PDF/imagen) mediante preprocesamiento OpenCV, extracción EasyOCR, reportes PDF/Excel/CSV, autenticación JWT y bot RPA en Playwright Firefox. | Python, FastAPI, OpenCV, EasyOCR, Playwright, SQLAlchemy, PostgreSQL, React, Tailwind CSS, Docker |
| [RoboMaze Solver — Búsqueda BFS/DFS](./Practica%204) | Visualizador interactivo de resolución de laberintos 2D que compara pasos, nodos explorados y rutas entre los algoritmos de búsqueda en anchura (BFS) y profundidad (DFS). | Python, Flask, React 19, Tailwind CSS, Docker |
| [SmartBot — Gestor de FAQs y Bot Telegram](./Practica2) | Panel administrativo autenticado para gestión de categorías y FAQs conectado a un bot de Telegram por polling asíncrono, con normalización de texto y bitácora en PostgreSQL. | Python, Flask, PostgreSQL, React, Docker, Telegram Bot API |
| [Buscador Lógico de Rutas](./Practica1) | Aplicación web para calcular la ruta más corta y rutas alternas entre ciudades mediante grafos lógicos e inserción dinámica de conexiones en SWI-Prolog. | Python, Flask, SWI-Prolog (`pyswip`), HTML/JS, Tailwind CSS |

## Arquitectura del sistema

```mermaid
flowchart LR
    UI["Interfaces Web SPA (React + Vite / Tailwind)"] -->|"REST API / JSON"| API["Backends en Capas (FastAPI / Flask)"]
    TG["Telegram Bot API"] -->|"Polling HTTP"| API

    subgraph Engines["Motores de IA y Automatización"]
        direction TB
        Logic["Inferencia Simbólica y Grafos (SWI-Prolog / BFS-DFS)"]
        Vision["Visión, OCR y RPA (OpenCV + EasyOCR + Playwright)"]
    end

    API --> Logic
    API --> Vision
    API --> Data["Persistencia (PostgreSQL / JSON)"]
    Docker["Docker Compose & Nginx"] -.->|"Orquestación"| UI
    Docker -.->|"Orquestación"| API
```

## Stack tecnológico

| Categoría | Tecnologías |
| :--- | :--- |
| **IA, Visión & Automatización** | SWI-Prolog (`pyswip`), OpenCV (`opencv-python-headless`), EasyOCR, Playwright (RPA headless Firefox), algoritmos BFS/DFS, Telegram Bot API |
| **Backend** | Python, FastAPI, Flask, SQLAlchemy, Pydantic, autenticación JWT (`PyJWT`, `bcrypt`), reportes (`fpdf2`, `openpyxl`, `pdf2image`) |
| **Frontend** | React 19, Vite, Tailwind CSS, Axios, Recharts, Nginx |
| **Datos & Contenedores** | PostgreSQL (`psycopg2`), persistencia JSON, Docker, Docker Compose |

## Mi rol y contribuciones

* Proyecto 100% individual: arquitectura de software, modelado de datos, desarrollo full-stack e infraestructura de los cinco módulos.
* Integración de motores de inferencia lógica en SWI-Prolog (`pyswip`), pipelines de procesamiento documental (OpenCV + EasyOCR) y automatización RPA headless (Playwright).
* Construcción de APIs REST modulares en FastAPI y Flask, interfaces SPA en React + Vite + Tailwind CSS, bots asíncronos de Telegram y despliegue reproducible con Docker Compose.

## Documentación técnica detallada

* **Doctor Byte (Sistema Experto):** [Manual Técnico](./Proyecto1/doc/Manual_Tecnico.md) · [Manual de Usuario](./Proyecto1/doc/Manual_Usuario.md)
* **SmartInvoice (OCR, Visión y RPA):** [Manual Técnico](./Practica%203/docs/Manual%20Tecnico.md) · [Manual de Usuario](./Practica%203/docs/Manual%20Usuario.md)
* **RoboMaze Solver (BFS / DFS):** [Manual Técnico](./Practica%204/doc/Manual%20Tecnico.md) · [Manual de Usuario](./Practica%204/doc/Manual%20Usuario.md) · [README del Backend](./Practica%204/robomaze_backend/README.md)
* **SmartBot (FAQs y Telegram):** [Manual Técnico](./Practica2/doc/Manual%20Tecnico.md) · [Manual de Usuario](./Practica2/doc/Manual%20Usuario.md)
* **Buscador Lógico de Rutas:** [Manual Técnico](./Practica1/doc/ManualTecnico.md) · [Manual de Usuario](./Practica1/doc/ManualUsuario.md)

## Guía rápida de instalación y ejecución local

1. Copia la plantilla `.env.example` en el módulo que desees ejecutar y configura las variables requeridas:

   ```bash
   cp .env.example .env
   ```

2. **Módulos contenedorizados (`SmartInvoice`, `RoboMaze Solver`, `SmartBot`):**

   ```bash
   # Ejemplo en Practica 3, Practica 4 o Practica2
   docker compose up --build
   ```

3. **Módulos con SWI-Prolog (`Doctor Byte`, `Buscador Lógico de Rutas`):**
   * Requiere tener instalado **SWI-Prolog** en el sistema.

   ```bash
   # Backend (Proyecto1/backend o Practica1)
   python -m venv venv && source venv/bin/activate
   pip install -r requirements.txt
   python app.py

   # Frontend (en Proyecto1/frontend)
   npm install && npm run dev
   ```
