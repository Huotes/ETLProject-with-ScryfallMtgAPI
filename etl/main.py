"""Pipeline ETL — Scryfall → MongoDB."""

import logging
import time

from etl.extract import download_bulk_cards
from etl.transform import transform_cards
from etl.load import load_cards

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger(__name__)


def main() -> None:
    start = time.perf_counter()

    log.info("=== EXTRACT ===")
    download_bulk_cards()

    log.info("=== TRANSFORM + LOAD ===")
    load_cards(transform_cards())

    elapsed = time.perf_counter() - start
    log.info("Pipeline completo em %.1fs", elapsed)


if __name__ == "__main__":
    main()
