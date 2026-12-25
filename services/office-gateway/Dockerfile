FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir fastapi==0.115.6 uvicorn==0.32.1 psycopg2-binary==2.9.10 httpx==0.28.1
COPY services/common /app/common
COPY services/office-gateway /app/svc
ENV PYTHONPATH=/app
EXPOSE 4098
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "4098"]
