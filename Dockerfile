# Helium Discord bot — Python 3.12 is the minimum supported runtime.
FROM python:3.12-slim

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt requirements.lock ./
RUN pip install --no-cache-dir -r requirements.lock \
    && pip install --no-cache-dir --no-deps googletrans==4.0.0rc1

COPY . .

RUN useradd -r -u 1001 -g users helium \
    && mkdir -p logs bot_settings \
    && chown -R helium:users /app

USER helium

ENV PYTHONUNBUFFERED=1 \
    HELIUM_LOG_FILE=

CMD ["python", "helium.py"]
