FROM python:3.13

WORKDIR /usr/local/app

# Dependências do sistema
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Instalar uv
RUN curl -LsSf https://astral.sh/uv/install.sh | sh

# Copiar dependências
COPY ../uv.lock .

# Copiar código e script
COPY ../src ./src
COPY start-dev.sh .

RUN chmod +x start-dev.sh

EXPOSE 8000

CMD ["./start-dev.sh"]
