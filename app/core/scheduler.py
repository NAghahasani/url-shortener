# app/core/scheduler.py

import schedule
import time
import threading
import logging
import sys
import os

# Ensure the 'app' directory is in the Python path for imports to work correctly
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from app.core.database import SessionLocal
from app.repositories.url import UrlRepository
from app.services.url import UrlService

logger = logging.getLogger(__name__)


# --- Command Execution Logic ---
def execute_cleanup():
    """
    Executes the expired URL deletion logic. This is the same logic as the CLI command.
    """
    logger.info("Starting scheduled URL cleanup process...")

    db_session = SessionLocal()
    try:
        url_repo = UrlRepository(db=db_session)
        url_service = UrlService(url_repo=url_repo)

        deleted_count = url_service.cleanup_expired_links()

        logger.info(f"Successfully deleted {deleted_count} expired links during scheduled run.")

    except Exception as e:
        logger.error(f"Error during scheduled cleanup command: {e}")
        db_session.rollback()

    finally:
        db_session.close()


# --- Scheduler Thread Setup ---
def schedule_cleanup_task():
    """
    Sets up the schedule and runs the loop in a separate thread.
    """
    # Set the schedule (e.g., run every 5 minutes)
    schedule.every(10).minutes.do(execute_cleanup)

    while True:
        schedule.run_pending()
        time.sleep(1)


def start_scheduler_thread():
    """
    Starts the scheduler logic in a separate daemon thread when the application starts up.
    """
    scheduler_thread = threading.Thread(target=schedule_cleanup_task)
    scheduler_thread.daemon = True
    scheduler_thread.start()
    logger.info("Scheduler thread started successfully and is set to run every 5 minutes.")