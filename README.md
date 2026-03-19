# MTG ETL — Scryfall → MongoDB

Pipeline ETL em Python que consome o bulk da Scryfall (~100k+ cartas), processa em streaming e carrega no MongoDB com bulk writes.

## Stack

Python 3.12 · MongoDB 7 · Docker Compose · ijson (streaming) · PyMongo (bulk_write)

## Rodar

```bash
docker compose up --build
```

Sem Docker (requer MongoDB local):

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m etl.main
```

## Estrutura

```
etl/
├── config.py      # Variáveis de ambiente
├── extract.py     # Download em streaming pro disco
├── transform.py   # Normalização via ijson (streaming)
├── load.py        # bulk_write em batches de 5k
└── main.py        # Orquestra o pipeline
```

## Configuração (env vars)

| Variável | Default | Descrição |
|---|---|---|
| `MONGO_URI` | `mongodb://localhost:27017` | URI do MongoDB |
| `MONGO_DB` | `mtg` | Nome do banco |
| `BATCH_SIZE` | `5000` | Tamanho do batch no bulk_write |
