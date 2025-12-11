from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Index
from app.models.base import Base

class Url(Base):
    __tablename__ = "urls"

    id = Column(Integer, primary_key=True, index=True)
    original_url = Column(String, index=True, nullable=False)
    short_code = Column(String(10), unique=True, index=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    expires_at = Column(DateTime, nullable=True)

    def __repr__(self):
        return f"<Url(id={self.id}, short_code='{self.short_code}')>"

Index('short_code_idx', Url.short_code, unique=True)