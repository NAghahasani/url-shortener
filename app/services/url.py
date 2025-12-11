from datetime import datetime, timedelta
from typing import List, Optional
from sqlalchemy.orm import Session
from app.repositories.url import UrlRepository
from app.schemas.url import UrlCreate, UrlInDB
from app.models.url import Url
from app.services.code_generator import generate_short_code
from app.core.config import LINK_TTL_SECONDS
from app.exceptions import ShortCodeConflictError, UrlNotFoundError


class UrlService:
    def __init__(self, url_repo: UrlRepository):
        """
        Initializes the service with the UrlRepository via Constructor Injection. [cite: 363]
        """
        self.url_repo = url_repo

    def create_short_link(self, url_in: UrlCreate) -> UrlInDB:
        """
        Creates a short link, ensuring the short code is unique. [cite: 434]

        Note: We iterate until a unique code is generated. [cite: 510]
        """
        MAX_RETRIES = 5

        # Calculate expiration time for the bonus feature [cite: 481]
        expires_at = datetime.utcnow() + timedelta(seconds=LINK_TTL_SECONDS)

        for _ in range(MAX_RETRIES):
            short_code = generate_short_code()
            # Check for uniqueness in the database [cite: 509]
            if not self.url_repo.get_url_by_short_code(short_code):
                db_url = self.url_repo.create_url(url_in, short_code, expires_at)
                return UrlInDB.model_validate(db_url)

        # If max retries reached, raise an exception
        raise ShortCodeConflictError(detail="Could not generate a unique short code.")

    def get_original_url(self, short_code: str) -> Optional[UrlInDB]:
        """
        Retrieves the original URL by the short code.
        Also checks if the link has expired (Bonus Feature).
        """
        db_url = self.url_repo.get_url_by_short_code(short_code)

        if not db_url:
            return None

        # Expiry Check (Bonus TTL Feature)
        is_expired = False
        if db_url.expires_at and db_url.expires_at < datetime.utcnow():
            is_expired = True

        # Implicit expiry check (if expires_at is NULL, use created_at + TTL)
        elif db_url.expires_at is None:
            expiry_time = db_url.created_at + timedelta(seconds=LINK_TTL_SECONDS)
            if expiry_time < datetime.utcnow():
                is_expired = True

        if is_expired:
            # We assume expired links should behave as 'not found'
            # and will be cleaned up by the command later.
            raise UrlNotFoundError(detail="URL not found or has expired.")

        return UrlInDB.model_validate(db_url)

    def get_all_short_links(self) -> List[UrlInDB]:
        """Fetches all short links from the repository."""
        db_urls = self.url_repo.get_all_urls()
        return [UrlInDB.model_validate(url) for url in db_urls]

    def delete_short_link(self, short_code: str) -> Optional[UrlInDB]:
        """Deletes a short link by its code."""
        deleted_url = self.url_repo.delete_url_by_short_code(short_code)
        if not deleted_url:
            return None
        return UrlInDB.model_validate(deleted_url)

    def cleanup_expired_links(self) -> int:
        """Command to manually trigger cleanup of expired links (Bonus)."""
        return self.url_repo.delete_expired_urls(LINK_TTL_SECONDS)