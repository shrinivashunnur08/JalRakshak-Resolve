# EXPERIMENTAL CLOUD STAGING ONLY — SQLite is ephemeral, no real authentication.
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY server ./server
COPY web ./web
COPY scripts/start_combined.sh ./scripts/start_combined.sh
COPY .env.example ./.env.example
RUN mkdir -p /app/data
ENV PORT=8080 DB_DIR=/app/data INVENTORY_URL=http://127.0.0.1:8011
CMD ["sh", "scripts/start_combined.sh"]
