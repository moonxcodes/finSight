# 1. Start from a small official Linux image with Python 3.13
FROM python:3.13-slim

# 2. Python settings for containers: no .pyc files, logs appear immediately
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# 3. Work inside /app in the container
WORKDIR /app

# 4. Install packages first, so this slow layer is cached when only code changes
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy the code and the embeddings database
COPY app/ ./app/
COPY chroma_db/ ./chroma_db/

# 6. Document the port, and start the server
EXPOSE 8000
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]