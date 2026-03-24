"""
ETL Pipeline - Extração, Transformação e Carga de Dados
========================================================
Este pipeline demonstra um fluxo ETL containerizado com Docker:
  1. EXTRACT  - Coleta dados de uma API REST pública (JSONPlaceholder)
  2. TRANSFORM - Limpa, enriquece e estrutura os dados com pandas
  3. LOAD - Persiste os dados transformados em banco SQLite

Autor: Aecio Junior
Data: Março/2026
"""

import os
import sys
import logging
import json
from datetime import datetime

import pandas as pd
import requests
from sqlalchemy import create_engine, text

# ---------------------------------------------------------------------------
# Configuração de logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Parâmetros (podem ser sobrescritos por variáveis de ambiente)
# ---------------------------------------------------------------------------
API_BASE_URL = os.getenv("API_BASE_URL", "https://jsonplaceholder.typicode.com")
DB_PATH = os.getenv("DB_PATH", "/app/data/etl_data.db")
ENDPOINTS = ["users", "posts", "comments"]


# ===========================================================================
# EXTRACT — Coleta de dados da API
# ===========================================================================
def extract(endpoint: str) -> list[dict]:
    """Faz requisição GET a um endpoint e retorna a lista de registros."""
    url = f"{API_BASE_URL}/{endpoint}"
    logger.info(f"[EXTRACT] Requisitando {url} ...")
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    data = response.json()
    logger.info(f"[EXTRACT] {len(data)} registros obtidos de '{endpoint}'.")
    return data


# ===========================================================================
# TRANSFORM — Limpeza e enriquecimento
# ===========================================================================
def transform_users(raw: list[dict]) -> pd.DataFrame:
    """Transforma dados de usuários: normaliza campos aninhados."""
    df = pd.json_normalize(raw)
    # Seleciona e renomeia colunas relevantes
    df = df.rename(columns={
        "address.city": "city",
        "address.geo.lat": "latitude",
        "address.geo.lng": "longitude",
        "company.name": "company_name",
    })
    cols = ["id", "name", "username", "email", "phone",
            "city", "latitude", "longitude", "company_name"]
    df = df[[c for c in cols if c in df.columns]]
    # Converte coordenadas para float
    for col in ["latitude", "longitude"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    logger.info(f"[TRANSFORM] users: {len(df)} linhas, {len(df.columns)} colunas.")
    return df


def transform_posts(raw: list[dict]) -> pd.DataFrame:
    """Transforma posts: adiciona contagem de palavras no título e corpo."""
    df = pd.DataFrame(raw)
    df["title_word_count"] = df["title"].str.split().str.len()
    df["body_word_count"] = df["body"].str.split().str.len()
    df["title"] = df["title"].str.strip().str.capitalize()
    logger.info(f"[TRANSFORM] posts: {len(df)} linhas, {len(df.columns)} colunas.")
    return df


def transform_comments(raw: list[dict]) -> pd.DataFrame:
    """Transforma comentários: extrai domínio do e-mail e limpa texto."""
    df = pd.DataFrame(raw)
    df["email_domain"] = df["email"].str.split("@").str[-1].str.lower()
    df["body"] = df["body"].str.replace("\n", " ").str.strip()
    logger.info(f"[TRANSFORM] comments: {len(df)} linhas, {len(df.columns)} colunas.")
    return df


TRANSFORMERS = {
    "users": transform_users,
    "posts": transform_posts,
    "comments": transform_comments,
}


# ===========================================================================
# LOAD — Persistência no banco de dados
# ===========================================================================
def load(df: pd.DataFrame, table_name: str, engine) -> int:
    """Carrega o DataFrame em uma tabela SQLite (substitui se existir)."""
    rows = df.to_sql(table_name, engine, if_exists="replace", index=False)
    logger.info(f"[LOAD] Tabela '{table_name}': {len(df)} registros gravados.")
    return len(df)


# ===========================================================================
# ORQUESTRAÇÃO — Executa o pipeline completo
# ===========================================================================
def run_pipeline():
    """Executa o pipeline ETL completo para todos os endpoints."""
    start = datetime.now()
    logger.info("=" * 60)
    logger.info("PIPELINE ETL INICIADO")
    logger.info(f"API Base URL : {API_BASE_URL}")
    logger.info(f"Banco de Dados: {DB_PATH}")
    logger.info("=" * 60)

    # Garante que o diretório do banco exista
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

    engine = create_engine(f"sqlite:///{DB_PATH}")
    summary = {}

    for endpoint in ENDPOINTS:
        try:
            # Extract
            raw_data = extract(endpoint)

            # Transform
            transformer = TRANSFORMERS.get(endpoint)
            if transformer:
                df = transformer(raw_data)
            else:
                df = pd.DataFrame(raw_data)

            # Load
            count = load(df, endpoint, engine)
            summary[endpoint] = {"status": "OK", "rows": count}

        except requests.exceptions.RequestException as e:
            logger.error(f"[ERRO] Falha na extração de '{endpoint}': {e}")
            summary[endpoint] = {"status": "ERRO", "rows": 0}
        except Exception as e:
            logger.error(f"[ERRO] Falha no processamento de '{endpoint}': {e}")
            summary[endpoint] = {"status": "ERRO", "rows": 0}

    # Validação pós-carga
    logger.info("-" * 60)
    logger.info("VALIDAÇÃO PÓS-CARGA")
    with engine.connect() as conn:
        for table in ENDPOINTS:
            result = conn.execute(text(f"SELECT COUNT(*) FROM {table}"))
            count = result.scalar()
            logger.info(f"  Tabela '{table}': {count} registros no banco.")

    elapsed = (datetime.now() - start).total_seconds()
    logger.info("-" * 60)
    logger.info(f"PIPELINE CONCLUÍDO em {elapsed:.2f}s")
    logger.info(f"Resumo: {json.dumps(summary, indent=2)}")
    logger.info("=" * 60)


if __name__ == "__main__":
    run_pipeline()
