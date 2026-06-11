
CREATE TABLE categories (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


CREATE TABLE faqs (
    id SERIAL PRIMARY KEY,
    category_id INTEGER REFERENCES categories(id) ON DELETE CASCADE,
    question TEXT NOT NULL,
    answer TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


CREATE TABLE admin_users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla de Registro de Consultas (Auditoria del Bot)
CREATE TABLE query_logs (
    id SERIAL PRIMARY KEY,
    telegram_user VARCHAR(100),
    query_text TEXT NOT NULL,
    response_text TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla de Configuracion del Sistema (ID del grupo de Telegram)
CREATE TABLE system_config (
    id SERIAL PRIMARY KEY,
    key_name VARCHAR(50) UNIQUE NOT NULL,
    key_value VARCHAR(255) NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS settings (
    key VARCHAR(50) PRIMARY KEY,
    value VARCHAR(255)
);

INSERT INTO settings (key, value) VALUES ('telegram_group_id', '') ON CONFLICT DO NOTHING;


-- Insertar usuario administrador obligatorio
INSERT INTO admin_users (username, password_hash) 
VALUES ('IA1-User', 'IA1-password@_new');

-- Insertar 3 categorias base
INSERT INTO categories (name) VALUES 
('Horarios y Calendario'), 
('Requisitos y Trámites'), 
('Procedimientos Técnicos');

-- Insertar 20 preguntas frecuentes
INSERT INTO faqs (category_id, question, answer) VALUES
-- Categoria: Horarios y Calendario
(1, '¿A qué hora abren las oficinas de atención al estudiante?', 'Las oficinas están abiertas de lunes a viernes de 8:00 AM a 4:00 PM.'),
(1, '¿Cuándo inicia el próximo semestre?', 'El próximo semestre inicia oficialmente el 15 de julio de 2026.'),
(1, '¿Cuál es la fecha límite para la asignación de cursos?', 'La fecha límite para asignaciones es el 10 de julio de 2026 a las 23:59 hrs.'),
(1, '¿Cuándo son los exámenes parciales?', 'El calendario de exámenes parciales se publicará en el portal web la segunda semana de clases.'),
(1, '¿Hay atención los fines de semana?', 'No, las oficinas administrativas y laboratorios permanecen cerrados los fines de semana.'),
(1, '¿Cuándo es la fecha de entrega de la Práctica 2 de IA1?', 'La fecha límite de entrega de la práctica es el 12/06/2026.'),
(1, '¿A qué hora cierra la biblioteca central?', 'La biblioteca central cierra a las 8:00 PM de lunes a viernes.'),

-- Categoria: Requisitos y Tramites
(2, '¿Qué requisitos necesito para solicitar beca?', 'Debes presentar tu constancia de inscripción, promedio general mayor a 75 y DPI.'),
(2, '¿Cómo solicito una certificación de cursos?', 'Debes generar la orden de pago en el portal, cancelarla en el banco y solicitarla en control académico.'),
(2, '¿Cuáles son los requisitos de graduación?', 'Cierre de pensum, solvencia general, examen privado aprobado y trabajo de graduación (tesis o EPS).'),
(2, '¿Dónde descargo mi constancia de inscripción?', 'Puedes descargarla directamente desde tu perfil en el portal de control académico.'),
(2, '¿Qué hago si olvidé mi contraseña del portal?', 'Utiliza la opción "Olvidé mi contraseña" en el portal para recibir un enlace de recuperación en tu correo institucional.'),
(2, '¿Cómo puedo pedir una revisión de examen?', 'Debes presentar la solicitud por escrito al catedrático en los 3 días hábiles posteriores a la publicación de la nota.'),
(2, '¿Es obligatorio el seguro estudiantil?', 'Sí, el pago del seguro estudiantil es un requisito obligatorio anual para mantener la inscripción activa.'),

-- Categoria: Procedimientos Tecnicos
(3, '¿Cómo me conecto a la red WiFi de la facultad?', 'Utiliza tu carnet como usuario y tu PIN de control académico como contraseña en la red "FIUSAC-Alumnos".'),
(3, '¿Dónde puedo descargar software con licencia estudiantil?', 'Ingresa al portal de estudiantes, sección "Beneficios", donde encontrarás los enlaces para Office 365 y herramientas de desarrollo.'),
(3, '¿Cómo reporto un problema con mi correo institucional?', 'Envía un ticket de soporte al centro de cálculo universitario especificando tu número de carnet y el error.'),
(3, '¿Cuáles son los comandos básicos de Docker?', 'Algunos comandos útiles son: docker ps (ver contenedores), docker-compose up -d (levantar servicios) y docker logs (ver registros).'),
(3, '¿Cómo recupero acceso si mi cuenta fue bloqueada por intentos fallidos?', 'Tu cuenta se desbloqueará automáticamente después de 30 minutos. Si el problema persiste, contacta a soporte de TI.'),
(3, '¿Cuál es la URL de la plataforma virtual (UEDI)?', 'Puedes acceder a la plataforma a través de https://uedi.ingenieria.usac.edu.gt');
