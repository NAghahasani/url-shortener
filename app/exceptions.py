class ShortenerException(Exception):
    """Base class for custom shortener errors."""
    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail
        super().__init__(detail)

class ShortCodeConflictError(ShortenerException):
    """Raised when the generated short code is already in use (HTTP 409)."""
    def __init__(self, detail: str = "Short code conflict. Try again."):
        super().__init__(status_code=409, detail=detail)

class UrlNotFoundError(ShortenerException):
    """Raised when a URL is not found (HTTP 404)."""
    def __init__(self, detail: str = "URL not found."):
        super().__init__(status_code=404, detail=detail)