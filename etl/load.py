"""Load: inserção em lote no MongoDB com bulk_write."""

import logging
from itertools import islice
from typing import Generator

from pymongo import MongoClient, UpdateOne
from pymongo.collection import Collection

from etl.config import MONGO_URI, MONGO_DB, COLLECTION, BATCH_SIZE

log = logging.getLogger(__name__)


def _get_collection() -> Collection:
    client = MongoClient(MONGO_URI)
    return client[MONGO_DB][COLLECTION]


def _create_indexes(col: Collection) -> None:
    """Índices úteis para queries analíticas."""
    col.create_index("set")
    col.create_index("rarity")
    col.create_index("main_type")
    col.create_index("colors")
    col.create_index("cmc")
    log.info("Índices criados/verificados.")


def _batch(gen: Generator, size: int):
    """Fatia um generator em listas de tamanho fixo."""
    while True:
        chunk = list(islice(gen, size))
        if not chunk:
            break
        yield chunk


def load_cards(cards: Generator[dict, None, None]) -> None:
    """Upsert em batch"""
    col = _get_collection()
    _create_indexes(col)

    total, upserted = 0, 0

    for batch_cards in _batch(cards, BATCH_SIZE):
        ops = [
            UpdateOne({"_id": c["_id"]}, {"$set": c}, upsert=True)
            for c in batch_cards
        ]
        result = col.bulk_write(ops, ordered=False)
        upserted += result.upserted_count
        total += len(batch_cards)
        log.info(
            "Batch: %d | Total: %d | Novos: %d",
            len(batch_cards), total, upserted,
        )

    log.info("LOAD COMPLETO — Total: %d | Novos: %d", total, upserted)
