FROM python:3.11-slim

WORKDIR /app

# Copy requirements
COPY requirements.txt .

# Upgrade pip and install core dependencies
RUN pip install --upgrade pip

# Install Python packages with only bcrypt_sha256 for passlib
RUN pip install --no-cache-dir \
    fastapi \
    uvicorn \
    sqlalchemy \
    psycopg2-binary \
    python-multipart \
    python-jose \
    passlib[bcrypt_sha256] \
    pydantic \
    python-dotenv \
    requests \
    reportlab

# Copy main API file
COPY matchmaker_api.py .

# Copy data folder
COPY data ./data

# Copy backend files - create directory structure first
COPY backend/__init__.py ./backend/__init__.py
COPY backend/app/__init__.py ./backend/app/__init__.py
COPY backend/app/db.py ./backend/app/db.py
COPY backend/app/models.py ./backend/app/models.py
COPY backend/app/auth.py ./backend/app/auth.py
COPY backend/app/semantic_search.py ./backend/app/semantic_search.py
# Copy scripts directory
COPY backend/app/scripts/__init__.py ./backend/app/scripts/__init__.py
COPY backend/app/scripts/migrate_json_to_db.py ./backend/app/scripts/migrate_json_to_db.py
COPY backend/app/scripts/build_search_index.py ./backend/app/scripts/build_search_index.py

# Expose port
EXPOSE 8000

# Start the API server
CMD ["uvicorn", "matchmaker_api:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
