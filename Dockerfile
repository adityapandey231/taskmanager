FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN useradd -m appuser && mkdir -p /data && chown appuser /data
USER appuser

ENV DB_PATH=/data/tasks.db
EXPOSE 5000

CMD ["python", "app.py"]