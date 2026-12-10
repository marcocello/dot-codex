FROM python:3.13-slim
WORKDIR /app
COPY src/import_worker.py ./
USER 10001:10001
ENTRYPOINT ["python", "/app/import_worker.py"]
