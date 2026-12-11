# Imagen base ligera de Python 3.11 para producción en Render/GHCR
FROM python:3.11-slim

WORKDIR /app

# Instalar dependencias primero para aprovechar caché de Docker
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código de backend y frontend estático
COPY . .

# Exponer puerto estándar del servidor WSGI Gunicorn
EXPOSE 5000

# Iniciar aplicación Flask vía Gunicorn respetando la variable PORT de Render
CMD ["sh", "-c", "gunicorn --bind 0.0.0.0:${PORT:-5000} app:app"]
