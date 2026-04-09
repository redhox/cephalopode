# --- Stage 1: Build Frontend ---
FROM node:20-alpine AS build-frontend
WORKDIR /app
COPY vite-front/package*.json ./
RUN npm install
COPY vite-front/ .
RUN npm run build

# --- Stage 2: Final Image ---
FROM python:3.12-slim
WORKDIR /app

# Install system dependencies if needed (e.g., for psycopg2)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Install backend dependencies
COPY api/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend code
COPY api/ .

# Copy built frontend from Stage 1 into the 'static' folder expected by FastAPI
COPY --from=build-frontend /app/dist ./static

# Expose port
EXPOSE 8000

# Environment variables defaults
ENV DATABASE_TYPE=sqlite
ENV PORT=8000

# Run the unified application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
