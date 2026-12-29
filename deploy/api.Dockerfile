FROM python:3.12-slim
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ .
RUN useradd --create-home app && mkdir /data && chown app /data
USER app
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
