FROM python:3.11-slim

WORKDIR /app

# Install base requirements first (fast, cacheable)
COPY requirements-docker-base.txt .
RUN pip install --default-timeout=1000 --no-cache-dir -r requirements-docker-base.txt

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p media staticfiles

EXPOSE 8000

CMD python manage.py migrate && \
    python manage.py runserver 0.0.0.0:8000