FROM python:3.11-slim

WORKDIR /app

# Copiar requirements primero para aprovechar la caché de Docker
COPY requirements.txt .

# Instalar dependencias
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el resto del código fuente del backend
COPY . .

# Exponer el puerto 5000 para Flask
EXPOSE 5000

# Variables de entorno por defecto
ENV PYTHONUNBUFFERED=1
ENV FLASK_APP=app/main.py
ENV PYTHONPATH=/app

# Comando para ejecutar la aplicación
CMD ["python", "app/main.py"]
