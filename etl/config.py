"""Configuração centralizada via variáveis de ambiente."""

import os
from pathlib import Path

SCRYFALL_BULK_URL = "https://api.scryfall.com/bulk-data"
BULK_TYPE = "default_cards"

RAW_DATA_PATH = Path(os.getenv("RAW_DATA_PATH", "data/raw/cards.json"))

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
MONGO_DB = os.getenv("MONGO_DB", "mtg")
COLLECTION = os.getenv("COLLECTION", "cards")

BATCH_SIZE = int(os.getenv("BATCH_SIZE", "5000"))
DOWNLOAD_CHUNK_KB = 512
