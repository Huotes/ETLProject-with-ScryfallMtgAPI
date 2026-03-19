"""Transform: leitura em streaming e normalização das cartas."""

import logging
from typing import Generator
from decimal import Decimal

import ijson

from etl.config import RAW_DATA_PATH

log = logging.getLogger(__name__)

KEEP_FIELDS = {
    "id": "_id",
    "name": "name",
    "set": "set",
    "set_name": "set_name",
    "colors": "colors",
    "color_identity": "color_identity",
    "type_line": "type_line",
    "cmc": "cmc",
    "mana_cost": "mana_cost",
    "rarity": "rarity",
    "oracle_text": "oracle_text",
    "power": "power",
    "toughness": "toughness",
    "keywords": "keywords",
    "legalities": "legalities",
    "released_at": "released_at",
}


def _extract_main_type(type_line: str | None) -> str:
    if not type_line:
        return "Unknown"
    return type_line.split("—")[0].strip()


def _convert_decimals(obj):
    """Converte recursivamente Decimal -> float."""
    if isinstance(obj, Decimal):
        return float(obj)
    elif isinstance(obj, dict):
        return {k: _convert_decimals(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [_convert_decimals(v) for v in obj]
    return obj


def _normalize(card: dict) -> dict:
    doc = {dest: card.get(src) for src, dest in KEEP_FIELDS.items()}

    # Defaults
    doc["colors"] = doc.get("colors") or []
    doc["color_identity"] = doc.get("color_identity") or []
    doc["keywords"] = doc.get("keywords") or []

    # Campo derivado
    doc["main_type"] = _extract_main_type(doc["type_line"])

    # 🔥 Corrige Decimal (principal causa do erro)
    doc = _convert_decimals(doc)

    return doc


def transform_cards() -> Generator[dict, None, None]:
    """Gera cartas normalizadas via streaming — sem carregar tudo na RAM."""
    count = 0

    with open(RAW_DATA_PATH, "rb") as f:
        for card in ijson.items(f, "item"):
            yield _normalize(card)
            count += 1

            if count % 50_000 == 0:
                log.info("Transformadas: %d cartas", count)

    log.info("Transform finalizado: %d cartas", count)