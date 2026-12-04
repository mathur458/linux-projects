FROM python:3.13.2-slim-bookworm

ENV POETRY_VERSION=2.5.2 \
    POETRY_VIRTUALENVS_CREATE=false \
    POETRY_NO_INTERACTION=1 \
    PYTHONUNBUFFERED=1

RUN pip install --no-cache-dir "poetry==${POETRY_VERSION}"

WORKDIR /app

COPY pyproject.toml poetry.lock ./
RUN poetry install --only main --no-root

COPY app.py ./

EXPOSE 8080

CMD ["python", "-u", "app.py"]
