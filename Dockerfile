FROM python:3.14-slim

WORKDIR /app

RUN pip install --no-cache-dir poetry && \
    poetry config virtualenvs.create false

COPY pyproject.toml poetry.lock ./
RUN poetry install --no-interaction --no-root

COPY app/ ./app/

EXPOSE 8080

CMD ["python", "app/app.py"]
