FROM python:3.11-slim

# Logs inmediatos (sin búfer) y sin telemetría de Chroma
ENV PYTHONUNBUFFERED=1 \
    ANONYMIZED_TELEMETRY=False

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

CMD ["python", "-m", "app.bot"]
