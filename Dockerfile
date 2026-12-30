# Step 1: build the React pages
FROM node:22-slim AS web
WORKDIR /web
COPY portal/frontend/package*.json ./
RUN npm install
COPY portal/frontend/ ./
RUN npm run build

# Step 2: run FastAPI, which also shows those pages
FROM python:3.12-slim
WORKDIR /app
COPY portal/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY portal/__init__.py portal/main.py portal/
COPY --from=web /web/dist portal/static
CMD ["sh", "-c", "uvicorn portal.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
