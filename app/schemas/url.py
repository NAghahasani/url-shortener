from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional

# 1. Base Schema for common fields
class UrlBase(BaseModel):
    original_url: str = Field(..., max_length=2048, pattern=r'^(https?|ftp)://[^\s/$.?#].[^\s]*$')

# 2. Schema for creating a new link (Input)
class UrlCreate(UrlBase):
    pass

# 3. Schema for the final created link (Output/Response Model)
class UrlInDB(UrlBase):
    id: int
    short_code: str
    created_at: datetime
    expires_at: Optional[datetime] = None

    class Config:
        # Allows Pydantic to read ORM objects directly
        from_attributes = True

# 4. Schema for the generic response wrapper (Success/Failure)
class APIResponse(BaseModel):
    status: str
    data: Optional[list | dict | str] = None
    message: Optional[str] = None