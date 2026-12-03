FROM node:22-bookworm-slim AS frontend-build
WORKDIR /build/frontend
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app/backend
COPY backend/requirements.txt backend/requirements-gemini.txt ./
ARG JR_INSTALL_GEMINI=0
RUN pip install --no-cache-dir -r requirements.txt && \
    if [ "$JR_INSTALL_GEMINI" = "1" ]; then pip install --no-cache-dir -r requirements-gemini.txt; fi && \
    pip check
COPY backend/app/ ./app/
COPY --from=frontend-build /build/frontend/dist /app/frontend/dist
RUN useradd --create-home --uid 10001 jr && mkdir -p /app/backend/data && chown -R jr:jr /app/backend/data
USER jr
EXPOSE 10000
CMD ["sh", "-c", "echo JR_PROBE_START; timeout 75s python -u -m app.hosted_gemini_probe || echo JR_PROBE_INCOMPLETE; exec uvicorn app.hosted:app --host 0.0.0.0 --port ${PORT:-10000} --workers 1"]
