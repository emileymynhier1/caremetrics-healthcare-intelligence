# Local FastAPI image. Build the standalone browser demo separately with npm run build:public.
FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 MPLCONFIGDIR=/tmp/mpl
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend backend
COPY etl etl
COPY sql sql
COPY scripts scripts
RUN useradd --uid 10001 --create-home caremetrics && mkdir -p data/raw data/processed reports && chown -R caremetrics:caremetrics /app
USER caremetrics
EXPOSE 8000
CMD ["uvicorn","backend.main:app","--host","0.0.0.0","--port","8000"]
