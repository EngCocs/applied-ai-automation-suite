-- Crear ENUM para los estados de la factura
CREATE TYPE invoice_status_enum AS ENUM ('Pendiente', 'Procesado', 'Error', 'Rechazado');

-- Tabla de Usuarios
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    hashed_password VARCHAR(255) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE
);

-- Tabla de Proveedores
CREATE TABLE providers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    nit VARCHAR(50) NOT NULL UNIQUE,
    contact_email VARCHAR(100) NOT NULL
);

-- Tabla de Facturas
CREATE TABLE invoices (
    id SERIAL PRIMARY KEY,
    invoice_number VARCHAR(50) NOT NULL UNIQUE,
    issue_date DATE NOT NULL,
    provider_id INTEGER REFERENCES providers(id) ON DELETE SET NULL,
    extracted_provider_name VARCHAR(100),
    extracted_nit VARCHAR(50),
    subtotal DOUBLE PRECISION NOT NULL,
    taxes DOUBLE PRECISION NOT NULL,
    total DOUBLE PRECISION NOT NULL,
    file_path VARCHAR(255),
    status invoice_status_enum NOT NULL DEFAULT 'Pendiente',
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

-- Tabla de Bitácoras de Procesamiento
CREATE TABLE process_logs (
    id SERIAL PRIMARY KEY,
    timestamp TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    invoice_id INTEGER NOT NULL REFERENCES invoices(id) ON DELETE CASCADE,
    status invoice_status_enum NOT NULL,
    result_message TEXT NOT NULL
);

-- Índices de optimización
CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_providers_nit ON providers(nit);
CREATE INDEX idx_invoices_invoice_number ON invoices(invoice_number);

-- Usuario administrador por defecto
-- La contraseña es 'admin' hasheada con bcrypt
INSERT INTO users (username, email, hashed_password, is_active) 
VALUES (
    'admin', 
    'admin@smartinvoice.com', 
    '$2b$12$VqZ72fRftH1t.cZ/OMDB7uE6mEkT6j20gYVUrXOfgowjj5R7ZoxFK', 
    TRUE
);