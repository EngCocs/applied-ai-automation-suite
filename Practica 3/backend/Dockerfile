# Utilizar una imagen base oficial de Python ligera
FROM python:3.11-slim

# Configurar variables de entorno para optimizar Python
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Configurar el directorio de trabajo
WORKDIR /app

# Instalar dependencias del sistema necesarias para compilar/ejecutar PostgreSQL y visión computacional
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    # Dependencias de sistema requeridas para futuros módulos de OpenCV (Computer Vision)
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Copiar e instalar los requerimientos antes del código para aprovechar la caché de Docker
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar la aplicación completa
COPY app/ ./app/

# Exponer el puerto por defecto de FastAPI
EXPOSE 8000

# Ejecutar la aplicación con uvicorn en modo desarrollo/recarga activa
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
