import sys
import os
import logging

# Ensure the 'app' directory is in the Python path for imports to work
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.core.database import SessionLocal
from app.repositories.url import UrlRepository
from app.services.url import UrlService

# Basic logging setup
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def run_cleanup_command():
    """
    CLI command to delete expired URLs from the database.
    """
    logger.info("Starting expired URL cleanup process...")

    # 1. Open a database session
    db_session = SessionLocal()

    try:
        # 2. Setup the dependencies for the Service
        url_repo = UrlRepository(db=db_session)
        url_service = UrlService(url_repo=url_repo)

        # 3. Execute the cleanup logic
        deleted_count = url_service.cleanup_expired_links()

        logger.info(f"Successfully deleted {deleted_count} expired links.")

    except Exception as e:
        logger.error(f"Error during cleanup command: {e}")
        db_session.rollback()
        sys.exit(1)

    finally:
        # 4. Close the session
        db_session.close()


if __name__ == "__main__":
    run_cleanup_command()