from fastapi import Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.repositories.url import UrlRepository
from app.services.url import UrlService

# Dependency Injection function for UrlService
def get_url_service(db: Session = Depends(get_db)) -> UrlService:
    """Provides a UrlService instance with an injected UrlRepository."""
    url_repo = UrlRepository(db=db)
    return UrlService(url_repo=url_repo)