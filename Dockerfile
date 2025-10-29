FROM python:3.11-slim

WORKDIR /app

# Install required system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    gcc \
    g++ \
    libffi-dev \
    libpq-dev \
    python3-dev \
    postgresql-client \
    procps \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

# Upgrade pip & setuptools to avoid build errors
# Upgrade pip & setuptools and add Cython (needed for PyYAML)
RUN pip install --upgrade pip setuptools wheel Cython

RUN pip install -r requirements.txt

COPY . .



# Run the application
# CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]