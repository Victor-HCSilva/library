FROM python:3.13-slim

RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Configurações de ambiente
ENV UV_COMPILE_BYTECODE=1
ENV UV_LINK_MODE=copy
# ESTA LINHA É A CHAVE: Faz o container usar o venv do uv automaticamente
ENV PATH="/usr/local/app/.venv/bin:$PATH"

WORKDIR /usr/local/app

# Copiar arquivos de dependências
COPY pyproject.toml uv.lock ./

# Instalar dependências (Gera o .venv)
RUN uv sync --frozen --no-install-project --no-dev

# Copiar o restante do código
COPY . .

# Opcional: Instala o projeto atual (se o seu pyproject.toml tiver a definição [project])
RUN uv sync --frozen --no-dev

COPY ./.docker/start_dev.sh .
RUN chmod +x ./start_dev.sh

EXPOSE 8000

CMD ["sh", "./.docker/start_dev.sh"]
