FROM node:20-alpine

WORKDIR /app

# Copiar archivos de dependencias primero para optimizar la caché de capas de Docker
COPY package*.json ./

# Instalar dependencias
RUN npm install

# Copiar el código fuente
COPY . .

# Exponer el puerto por defecto de Vite
EXPOSE 5173

# Ejecutar el servidor de desarrollo de Vite vinculándolo a la red (0.0.0.0)
CMD ["npm", "run", "dev", "--", "--host"]
