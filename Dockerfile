FROM python:3.11-slim
WORKDIR /app

RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

RUN pip install poetry
COPY pyproject.toml poetry.lock* /app/
RUN poetry config virtualenvs.create false
RUN poetry install --no-interaction --no-ansi --no-root
COPY . /app
ENV PYTHONPATH=/app/src
EXPOSE 8000
CMD ["uvicorn", "src.chanakya.main:app", "--host", "0.0.0.0", "--port", "8000"]