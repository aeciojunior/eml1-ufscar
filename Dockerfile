# =============================================================================
# Dockerfile - Pipeline ETL Python Containerizado
# =============================================================================
# Descrição: Este Dockerfile cria uma imagem personalizada para executar um
#            pipeline ETL (Extract, Transform, Load) desenvolvido em Python.
#            O pipeline extrai dados de uma API REST pública, transforma-os
#            com pandas e persiste o resultado em um banco SQLite.
#
# Imagem base: python:3.12-slim (Debian slim - menor footprint)
# Autor: Aecio Junior
# Data: Março/2026
# =============================================================================

# -----------------------------------------------------------------------------
# ESTÁGIO 1: Imagem base
# -----------------------------------------------------------------------------
# Utiliza a imagem oficial do Python 3.12 na versão slim, que é baseada em
# Debian mas sem pacotes extras desnecessários, reduzindo o tamanho final.
FROM python:3.12-slim

# -----------------------------------------------------------------------------
# Metadados da imagem (boas práticas OCI)
# -----------------------------------------------------------------------------
# LABEL adiciona informações descritivas à imagem, úteis para identificação
# e documentação quando armazenada em um registry como o Docker Hub.
LABEL maintainer="Aecio Junior <aecio.junior@ibm.com>"
LABEL description="Pipeline ETL Python containerizado - Pós-graduação EML 1.1"
LABEL version="1.0.0"

# -----------------------------------------------------------------------------
# Variáveis de ambiente
# -----------------------------------------------------------------------------
# PYTHONUNBUFFERED=1 faz com que os logs do Python apareçam imediatamente
# no stdout do container, sem buffering. Essencial para monitoramento.
# PYTHONDONTWRITEBYTECODE=1 evita a criação de arquivos .pyc, mantendo
# o container mais limpo.
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Variáveis configuráveis do pipeline (podem ser sobrescritas no docker run)
ENV API_BASE_URL=https://jsonplaceholder.typicode.com
ENV DB_PATH=/app/data/etl_data.db

# -----------------------------------------------------------------------------
# Diretório de trabalho
# -----------------------------------------------------------------------------
# WORKDIR define o diretório padrão dentro do container. Todos os comandos
# subsequentes (COPY, RUN, CMD) serão executados a partir deste caminho.
WORKDIR /app

# -----------------------------------------------------------------------------
# Instalação de dependências (camada cacheável)
# -----------------------------------------------------------------------------
# Copiamos APENAS o requirements.txt primeiro, antes do código-fonte.
# Isso aproveita o cache de camadas do Docker: se as dependências não
# mudaram, esta camada não será reconstruída, acelerando o build.
COPY requirements.txt .

# Instala as dependências Python sem cache do pip (reduz tamanho da imagem)
# e sem armazenar pacotes .whl baixados.
RUN pip install --no-cache-dir -r requirements.txt

# -----------------------------------------------------------------------------
# Cópia do código-fonte
# -----------------------------------------------------------------------------
# Copia o diretório src/ (contendo o pipeline) para dentro do container.
# Esta camada é invalidada sempre que o código-fonte mudar, mas as
# dependências (camada anterior) permanecerão em cache.
COPY src/ ./src/

# -----------------------------------------------------------------------------
# Criação do diretório de dados
# -----------------------------------------------------------------------------
# Cria o diretório onde o banco SQLite será armazenado. Usar um diretório
# dedicado facilita o uso de volumes Docker para persistência.
RUN mkdir -p /app/data

# -----------------------------------------------------------------------------
# Ponto de entrada (comando padrão)
# -----------------------------------------------------------------------------
# CMD define o comando executado quando o container inicia.
# Utilizamos a forma exec (array JSON) em vez da forma shell, pois isso
# garante que o processo Python receba sinais do sistema (SIGTERM, etc.)
# diretamente, permitindo graceful shutdown.
CMD ["python", "src/etl_pipeline.py"]
