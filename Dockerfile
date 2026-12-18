#https://doka.guide/tools/dockerfile/
FROM python:3.12-slim
RUN mkdir -p /musicast/data && mkdir -p /musicast/music && mkdir -p /musicast/py
WORKDIR /musicast
COPY . /musicast
# Установка зависимостей
RUN apt-get update && apt-get install -y ffmpeg && rm -rf /var/lib/apt/lists/*
# Установка Python-зависимостей
RUN python3 -m venv .venv && pip install nicegui
# Открытие порта
EXPOSE 8080
EXPOSE 8901
VOLUME ["/musicast/data"]
VOLUME ["/musicast/music"]
VOLUME ["/musicast/py"]
CMD ["python3", "py/main.py"]