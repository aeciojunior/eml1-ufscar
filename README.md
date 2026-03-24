# Pipeline ETL Python — Containerizado com Docker

## Descrição do Projeto

Este projeto implementa um **pipeline ETL (Extract, Transform, Load)** containerizado com Docker, desenvolvido como atividade avaliativa da disciplina **EML 1.1 — Dockerfile e construção de imagem Docker**.

O pipeline realiza as seguintes etapas:

1. **Extract (Extração):** Coleta dados de três endpoints da API pública [JSONPlaceholder](https://jsonplaceholder.typicode.com) — `users`, `posts` e `comments`.
2. **Transform (Transformação):** Limpa, normaliza e enriquece os dados utilizando a biblioteca `pandas`. Exemplos: normalização de campos JSON aninhados (endereço, coordenadas, empresa), cálculo de contagem de palavras em posts e extração do domínio de e-mail em comentários.
3. **Load (Carga):** Persiste os DataFrames transformados em um banco de dados **SQLite** via `SQLAlchemy`, com validação pós-carga.

---

## Tecnologias Utilizadas

| Tecnologia   | Versão  | Função                              |
|--------------|---------|-------------------------------------|
| Python       | 3.12    | Linguagem do pipeline               |
| pandas       | 2.2.3   | Transformação e manipulação de dados|
| requests     | 2.32.3  | Requisições HTTP à API              |
| SQLAlchemy   | 2.0.36  | Abstração de banco de dados (ORM)   |
| SQLite       | —       | Banco de dados de destino           |
| Docker       | 27+     | Containerização da aplicação        |

---

## Estrutura do Projeto

```
etl-pipeline-docker/
├── Dockerfile              # Definição da imagem Docker (comentado)
├── docker-compose.yml      # Orquestração com Docker Compose
├── requirements.txt        # Dependências Python
├── .dockerignore           # Arquivos ignorados no build
├── .gitignore              # Arquivos ignorados no Git
├── README.md               # Este arquivo
└── src/
    └── etl_pipeline.py     # Código-fonte do pipeline ETL
```

---

## Dockerfile — Decisões de Design

O `Dockerfile` foi construído seguindo boas práticas:

- **Imagem base enxuta:** `python:3.12-slim` para reduzir o tamanho final da imagem.
- **Cache de camadas:** O `requirements.txt` é copiado e instalado antes do código-fonte, aproveitando o cache do Docker quando as dependências não mudam.
- **Variáveis de ambiente configuráveis:** `API_BASE_URL` e `DB_PATH` podem ser sobrescritas no `docker run`, tornando o pipeline flexível.
- **Sem cache do pip:** Flag `--no-cache-dir` para minimizar o tamanho da imagem.
- **Forma exec no CMD:** Garante que o processo Python receba sinais do sistema operacional corretamente.
- **Comentários detalhados:** Cada instrução do Dockerfile está documentada.

---

## Como Executar

### Pré-requisitos

- [Docker](https://docs.docker.com/get-docker/) instalado (versão 20+)
- Conexão com a internet (para acessar a API JSONPlaceholder)

### Opção 1: Usando a imagem do Docker Hub

```bash
# Baixar e executar diretamente do Docker Hub
docker pull <seu-usuario>/etl-pipeline-python:1.0.0
docker run --rm <seu-usuario>/etl-pipeline-python:1.0.0
```

### Opção 2: Build local

```bash
# 1. Clonar o repositório
git clone https://github.com/aeciojunior/eml1-ufscar.git
cd etl-pipeline-docker

# 2. Construir a imagem
docker build -t etl-pipeline-python:1.0.0 .

# 3. Executar o container
docker run --rm etl-pipeline-python:1.0.0
```

### Opção 3: Docker Compose

```bash
# Executa com volume persistente para o banco de dados
docker compose up --build
```

### Persistindo dados com volume

```bash
# Monta um volume local para manter o banco SQLite
docker run --rm -v etl-data:/app/data etl-pipeline-python:1.0.0
```

### Sobrescrevendo variáveis de ambiente

```bash
docker run --rm \
  -e API_BASE_URL=https://jsonplaceholder.typicode.com \
  -e DB_PATH=/app/data/meu_banco.db \
  etl-pipeline-python:1.0.0
```

---

## Publicação no Docker Hub

```bash
# 1. Login no Docker Hub
docker login

# 2. Tag da imagem
docker tag etl-pipeline-python:1.0.0 <seu-usuario>/etl-pipeline-python:1.0.0

# 3. Push para o Docker Hub
docker push <seu-usuario>/etl-pipeline-python:1.0.0
```

---

## Saída Esperada

Ao executar o container, a saída no terminal será semelhante a:

```
============================================================
PIPELINE ETL INICIADO
API Base URL : https://jsonplaceholder.typicode.com
Banco de Dados: /app/data/etl_data.db
============================================================
[EXTRACT] Requisitando https://jsonplaceholder.typicode.com/users ...
[EXTRACT] 10 registros obtidos de 'users'.
[TRANSFORM] users: 10 linhas, 9 colunas.
[LOAD] Tabela 'users': 10 registros gravados.
[EXTRACT] Requisitando https://jsonplaceholder.typicode.com/posts ...
[EXTRACT] 100 registros obtidos de 'posts'.
[TRANSFORM] posts: 100 linhas, 6 colunas.
[LOAD] Tabela 'posts': 100 registros gravados.
[EXTRACT] Requisitando https://jsonplaceholder.typicode.com/comments ...
[EXTRACT] 500 registros obtidos de 'comments'.
[TRANSFORM] comments: 500 linhas, 6 colunas.
[LOAD] Tabela 'comments': 500 registros gravados.
------------------------------------------------------------
VALIDAÇÃO PÓS-CARGA
  Tabela 'users': 10 registros no banco.
  Tabela 'posts': 100 registros no banco.
  Tabela 'comments': 500 registros no banco.
------------------------------------------------------------
PIPELINE CONCLUÍDO em 1.23s
============================================================
```

---

## Autor

**Aecio Junior**  
Pós-graduação — EML 1.1: Dockerfile e construção de imagem Docker  
Março/2026

---

## Licença

Este projeto é de uso acadêmico e pode ser removido após avaliação.
