FROM python:3.11-slim 

WORKDIR /app

ENV PYTHONPATH=/app

COPY api/ /app/api/

COPY core/ /app/core/
 
RUN pip install --no-cache-dir -r core/requirements.txt

CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
