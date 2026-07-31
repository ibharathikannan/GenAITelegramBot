# ---- Stage 1: build the Angular admin frontend ----
FROM node:20-alpine AS frontend-build

WORKDIR /frontend
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# ---- Stage 2: Python backend (FastAPI admin API + Telegram bot) ----
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Install dependencies
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend application code
COPY main.py database.py api.py seed_data.py ./

# Copy the built Angular app; api.py serves it as static files at "/"
COPY --from=frontend-build /frontend/dist/frontend/browser ./frontend_dist

# Run as a non-root user
RUN useradd --create-home appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

# Serves the admin API + Angular UI on :8000 and runs the Telegram bot's
# polling loop in the same process (started from api.py's startup event).
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]
