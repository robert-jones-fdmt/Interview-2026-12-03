FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir uv

COPY pyproject.toml uv.lock /app/
RUN uv sync --frozen

COPY src/ /app/src/
COPY files/ /app/files/

ENV ETL_INPUT_DIR=files
ENV ETL_OUTPUT_DIR=output
ENV ETL_CHUNK_ROWS=1000

CMD ["uv", "run", "python", "-m", "src"]
