FROM python:3.14-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libcairo2 \
    libffi-dev \
    libgdk-pixbuf-2.0-0 \
    libpango-1.0-0 \
    libpangocairo-1.0-0 \
    shared-mime-info \
 && rm -rf /var/lib/apt/lists/*

COPY . /app
WORKDIR /app

# Install pinned, hash-verified build tools from wheels.
RUN python3 -m pip install \
        --no-cache-dir \
        --require-hashes \
        --only-binary=:all: \
        -r requirements-build.txt \
 && python3 -m pip install \
        --no-cache-dir \
        --require-hashes \
        --only-binary=:all: \
        --no-binary=docopt \
        --no-build-isolation \
        -r requirements.txt \
 && python3 -m pip install \
        --no-cache-dir \
        --no-deps \
        --no-build-isolation \
        --no-index \
        .

EXPOSE 8080

ENV NUM_WORKERS=3
ENV TIMEOUT=120

CMD ["sh", "-c", "exec gunicorn --bind 0.0.0.0:8080 --timeout \"$TIMEOUT\" --workers \"$NUM_WORKERS\" --no-control-socket wsgi:application"]
#CMD ["gunicorn", "--bind", "0.0.0.0:5001", "--timeout", "$TIMEOUT", "--workers", "$NUM_WORKERS", "wsgi:app"]

