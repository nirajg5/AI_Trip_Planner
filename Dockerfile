FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt pyproject.toml setup.py README.md ./
COPY src ./src
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

COPY agent ./agent
COPY config ./config
COPY exception ./exception
COPY logger ./logger
COPY prompt_library ./prompt_library
COPY tools ./tools
COPY utils ./utils
COPY main.py ./main.py
COPY frontend ./frontend

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
