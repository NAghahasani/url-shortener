from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
import uvicorn
import logging
from app.routers import urls
from app.schemas.url import APIResponse  # Import our custom response model

# Basic logging setup
logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title="AUT URL Shortener API",
    description="Midterm project for Back-end Software Engineering Course.",
    version="1.0.0",
)


# --- Custom Exception Handler for Validation Errors (400) ---
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Overrides default FastAPI validation handler (422) to enforce 400 Bad Request
    and the required JSON response format (status: failure).
    """
    error_detail = exc.errors()

    # Extract the first error message
    error_message = f"Invalid input for field '{error_detail[0]['loc'][-1]}': {error_detail[0]['msg']}"

    # Return a response that conforms to the required APIResponse format
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content=APIResponse(
            status="failure",
            message=error_message
        ).model_dump()
    )


# Include the main router
app.include_router(urls.router)

# Main server command
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)