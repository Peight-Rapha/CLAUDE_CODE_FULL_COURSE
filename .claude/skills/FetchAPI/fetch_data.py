"""Fetch DBT Masterclass CSV datasets asynchronously and log the results."""

import asyncio
import logging
from datetime import datetime
from pathlib import Path

import httpx

URLS = [
    "https://raw.githubusercontent.com/anshlambagit/AnshLambaYoutube/refs/heads/main/DBT_Masterclass/dim_customer.csv",
    "https://raw.githubusercontent.com/anshlambagit/AnshLambaYoutube/refs/heads/main/DBT_Masterclass/dim_store.csv",
    "https://raw.githubusercontent.com/anshlambagit/AnshLambaYoutube/refs/heads/main/DBT_Masterclass/dim_date.csv",
    "https://raw.githubusercontent.com/anshlambagit/AnshLambaYoutube/refs/heads/main/DBT_Masterclass/dim_product.csv",
    "https://raw.githubusercontent.com/anshlambagit/AnshLambaYoutube/refs/heads/main/DBT_Masterclass/fact_sales.csv",
    "https://raw.githubusercontent.com/anshlambagit/AnshLambaYoutube/refs/heads/main/DBT_Masterclass/fact_returns.csv",
]

SKILL_ROOT = Path(__file__).resolve().parent


async def fetch_one(client: httpx.AsyncClient, url: str, data_dir: Path, logger: logging.Logger) -> None:
    """Fetch a single URL and save it as a CSV file, logging the outcome."""
    filename = url.rsplit("/", 1)[-1]
    logger.info("Requesting %s", url)
    try:
        response = await client.get(url, timeout=30.0)
        response.raise_for_status()
    except httpx.HTTPError as exc:
        logger.error("Failed to fetch %s: %s", url, exc)
        return

    dest = data_dir / filename
    dest.write_bytes(response.content)
    logger.info("Saved %s (%d bytes) -> %s", filename, len(response.content), dest)


async def main() -> None:
    """Fetch all configured URLs concurrently and log results to a timestamped log file."""
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    data_dir = SKILL_ROOT / "data" / timestamp
    data_dir.mkdir(parents=True, exist_ok=True)

    log_dir = SKILL_ROOT / "logs" / timestamp
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / "fetchAPI.log"

    logger = logging.getLogger("fetchAPI")
    logger.setLevel(logging.INFO)
    handler = logging.FileHandler(log_file, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))
    logger.addHandler(handler)

    logger.info("Starting fetch of %d URLs", len(URLS))

    async with httpx.AsyncClient() as client:
        await asyncio.gather(*(fetch_one(client, url, data_dir, logger) for url in URLS))

    saved_files = sorted(p.name for p in data_dir.iterdir())
    expected_files = {url.rsplit("/", 1)[-1] for url in URLS}
    missing = expected_files - set(saved_files)

    logger.info("Completed. %d/%d files saved successfully.", len(saved_files), len(URLS))
    if missing:
        logger.warning("Missing files: %s", ", ".join(sorted(missing)))

    print(f"Data directory: {data_dir}")
    print(f"Log file: {log_file}")
    print(f"Saved {len(saved_files)}/{len(URLS)} files")
    if missing:
        print(f"Missing: {', '.join(sorted(missing))}")


if __name__ == "__main__":
    asyncio.run(main())
