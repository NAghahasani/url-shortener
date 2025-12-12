from typing import Optional, List
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import select, delete
from app.models.url import Url
from app.schemas.url import UrlCreate


class UrlRepository:
    def __init__(self, db: Session):
        """
        Initializes the repository with a SQLAlchemy database session.
        This follows the Dependency Injection (DI) requirement.
        """
        self.db = db

    def create_url(self, url_in: UrlCreate, short_code: str, expires_at: Optional[datetime] = None) -> Url:
        """Saves a new short link record to the database."""
        db_url = Url(
            original_url=url_in.original_url,
            short_code=short_code,
            expires_at=expires_at
        )
        self.db.add(db_url)
        self.db.commit()
        self.db.refresh(db_url)
        return db_url

    def get_url_by_short_code(self, short_code: str) -> Optional[Url]:
        """Fetches a URL record using the unique short code."""
        stmt = select(Url).where(Url.short_code == short_code)
        return self.db.execute(stmt).scalar_one_or_none()

    def get_all_urls(self) -> List[Url]:
        """Fetches all short link records."""
        stmt = select(Url).order_by(Url.created_at.desc())
        return self.db.execute(stmt).scalars().all()

    def delete_url_by_short_code(self, short_code: str) -> Optional[Url]:
        """Deletes a URL record using the short code and returns the deleted object."""
        # Fetch the item first to return it
        db_url = self.get_url_by_short_code(short_code)

        if db_url:
            stmt = delete(Url).where(Url.short_code == short_code)
            self.db.execute(stmt)
            self.db.commit()
            return db_url
        return None

    # Method for the Bonus TTL Feature
    def delete_expired_urls(self, ttl_seconds: int) -> int:
        """Deletes all URLs whose creation time + TTL is less than now."""

        # We use 'expires_at' if set, otherwise calculate expiry based on 'created_at' + TTL
        # Note: The TTL logic can be complex, but for simplicity we rely on 'expires_at' set at creation.
        # If 'expires_at' is null, we assume it's created_at + TTL.

        now = datetime.utcnow()

        # 1. Condition for links where 'expires_at' is explicitly set and past
        expired_condition_explicit = Url.expires_at < now

        # 2. Condition for links where 'expires_at' is NULL, but created_at + ttl_seconds is past
        expiry_time_threshold = now - timedelta(seconds=ttl_seconds)
        expired_condition_implicit = (Url.expires_at == None) & (Url.created_at < expiry_time_threshold)

        # Combine conditions
        stmt = delete(Url).where(expired_condition_explicit | expired_condition_implicit)

        result = self.db.execute(stmt)
        self.db.commit()

        # result.rowcount returns the number of deleted rows
        return result.rowcount