FROM apache/superset:5.0.0

USER root

COPY --chown=superset:superset superset_config.py /app/
COPY --chown=superset:superset custom_security.py /app/
ENV SUPERSET_CONFIG_PATH=/app/superset_config.py

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        build-essential \
        libpq-dev \
        python3-dev && \
    rm -rf /var/lib/apt/lists/*

RUN . /app/.venv/bin/activate && \
    uv pip install \
        psycopg2-binary \
        redis \
        PyJWT \
        flask-cors

USER superset