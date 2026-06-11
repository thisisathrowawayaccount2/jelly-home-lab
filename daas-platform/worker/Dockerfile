FROM python:3.11-slim

ENV PYTHONPATH=/app

WORKDIR /app

ENV PYTHONUNBUFFERED=1

COPY core/requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt 

COPY worker/ .

COPY core/ /app/core 

CMD ["python", "worker.py"]
