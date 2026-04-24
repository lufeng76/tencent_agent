FROM node:22-slim AS frontend-build
WORKDIR /build/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ .
RUN npm run build
# Vite outDir is ../static, so build output lands at /build/static

FROM python:3.13-slim
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# Recreate the webapp package structure so "from webapp.backend import ..." works
RUN mkdir -p webapp/backend
COPY __init__.py webapp/
COPY backend/ webapp/backend/
COPY --from=frontend-build /build/static ./webapp/static/
ENV PORT=8080
EXPOSE 8080
CMD ["sh", "-c", "uvicorn webapp.backend.app:app --host 0.0.0.0 --port $PORT"]
