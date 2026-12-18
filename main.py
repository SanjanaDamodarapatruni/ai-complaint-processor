"""Entry point: python main.py"""
import sys
import time

from src.config import settings
from src.logger import get_logger
from src.report import save_outputs
from src.workflow import run_batch

logger = get_logger("main")


def main() -> int:
    if not settings.google_api_key:
        logger.error("GOOGLE_API_KEY is not set. Copy .env.example to .env and add your key.")
        return 1

    start = time.perf_counter()
    logger.info("Starting batch run on %s using %s", settings.data_dir, settings.model_name)
    try:
        results = run_batch(settings.data_dir)
    except FileNotFoundError as exc:
        logger.error(exc)
        return 1

    save_outputs(results, settings.output_dir)
    succeeded = sum(result.status == "Success" for result in results)
    logger.info("Done: %d succeeded, %d failed in %.1f seconds. Outputs in %s",
                succeeded, len(results) - succeeded, time.perf_counter() - start,
                settings.output_dir)
    return 0


if __name__ == "__main__":
    sys.exit(main())