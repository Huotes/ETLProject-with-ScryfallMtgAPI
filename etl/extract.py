"""Extract: download bulk da Scryfall com streaming direto pro disco."""

import logging
import requests

from etl.config import SCRYFALL_BULK_URL, BULK_TYPE, RAW_DATA_PATH, DOWNLOAD_CHUNK_KB

log = logging.getLogger(__name__)


def _get_download_url() -> str:
    """Busca a URL de download do bulk na API da Scryfall."""
    resp = requests.get(SCRYFALL_BULK_URL, timeout=30)
    resp.raise_for_status()
    bulk = next(b for b in resp.json()["data"] if b["type"] == BULK_TYPE)
    return bulk["download_uri"]


def download_bulk_cards() -> None:
    """Faz streaming do JSON direto pro disco"""
    if RAW_DATA_PATH.exists():
        log.info("Arquivo já existe: %s — pulando download.", RAW_DATA_PATH)
        return

    url = _get_download_url()
    log.info("Download iniciado: %s", url)

    RAW_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    chunk_size = DOWNLOAD_CHUNK_KB * 1024

    with requests.get(url, stream=True, timeout=300) as resp:
        resp.raise_for_status()
        total = 0
        with open(RAW_DATA_PATH, "wb") as f:
            for chunk in resp.iter_content(chunk_size=chunk_size):
                f.write(chunk)
                total += len(chunk)
                if total % (50 * 1024 * 1024) < chunk_size:
                    log.info("Baixados: %.0f MB", total / 1024 / 1024)

    log.info("Download completo: %.0f MB", total / 1024 / 1024)
