from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import RedirectResponse
from typing import List
import logging

from app.schemas.url import UrlCreate, UrlInDB, APIResponse
from app.services.url import UrlService
from app.dependencies import get_url_service
from app.exceptions import ShortenerException, UrlNotFoundError

# Configure logger for this module
logger = logging.getLogger(__name__)

router = APIRouter()


# --- Endpoint 1: Create Short Link (POST /urls) ---
@router.post(
    "/urls",
    response_model=APIResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Links"]
)
def create_link(
        url_in: UrlCreate,
        url_service: UrlService = Depends(get_url_service)
):
    """
    User Story 1: Creates a new short link for the provided original URL.
    Returns the created link and short code.
    """
    try:
        # Validate URL format implicitly via Pydantic schema validation

        created_url: UrlInDB = url_service.create_short_link(url_in)

        return APIResponse(
            status="success",
            data=created_url.model_dump(),
            message="Short link created successfully."
        )

    except ShortenerException as e:
        # Custom exceptions raised by the service layer
        logger.error(f"Error creating link: {e.detail}")
        raise HTTPException(
            status_code=e.status_code,
            detail=APIResponse(status="failure", message=e.detail).model_dump()
        )
    except Exception as e:
        # Catch unexpected errors (HTTP 500)
        logger.exception("Internal Server Error during link creation.")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=APIResponse(status="failure", message="Internal server error.").model_dump()
        )


# --- Endpoint 2: Get All Shortened Links (GET /urls) ---
@router.get(
    "/urls",
    response_model=APIResponse,
    status_code=status.HTTP_200_OK,
    tags=["Links"]
)
def get_all_links(
        url_service: UrlService = Depends(get_url_service)
):
    """
    User Story 3: Retrieves a list of all shortened links in the system.
    Returns an empty list in the data field if none are found.
    """
    try:
        all_links: List[UrlInDB] = url_service.get_all_short_links()

        # Ensure the response is in the required format (status, data: list)
        return APIResponse(
            status="success",
            data=[link.model_dump() for link in all_links]
        )

    except Exception as e:
        logger.exception("Internal Server Error during link retrieval.")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=APIResponse(status="failure", message="Internal server error.").model_dump()
        )


# --- Endpoint 3: Delete Short Link (DELETE /urls/{code}) ---
@router.delete(
    "/urls/{code}",
    response_model=APIResponse,
    status_code=status.HTTP_200_OK,
    tags=["Links"]
)
def delete_link(
        code: str,
        url_service: UrlService = Depends(get_url_service)
):
    """
    User Story 4: Deletes a short link by its short code.
    """
    try:
        deleted_url: Optional[UrlInDB] = url_service.delete_short_link(code)

        if not deleted_url:
            raise UrlNotFoundError(detail="URL not found.")

        return APIResponse(
            status="success",
            message="URL deleted successfully."
        )

    except ShortenerException as e:
        # Handles UrlNotFoundError (HTTP 404)
        raise HTTPException(
            status_code=e.status_code,
            detail=APIResponse(status="failure", message=e.detail).model_dump()
        )
    except Exception as e:
        logger.exception("Internal Server Error during link deletion.")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=APIResponse(status="failure", message="Internal server error.").model_dump()
        )


# --- Endpoint 4: Redirect to Original URL (GET /u/{code}) ---
@router.get(
    "/u/{code}",
    status_code=status.HTTP_302_FOUND,
    tags=["Redirect"]
)
def redirect_to_url(
        code: str,
        url_service: UrlService = Depends(get_url_service)
):
    """
    User Story 2: Finds the original URL for a given short code and redirects the user (HTTP 302).
    """
    try:
        link: Optional[UrlInDB] = url_service.get_original_url(code)

        # UrlService raises UrlNotFoundError if not found or expired
        if not link:
            # Fallback in case service returns None without raising (shouldn't happen)
            raise UrlNotFoundError(detail="URL not found.")

        # Perform the redirect with HTTP 302 (Found) as required by the AC
        return RedirectResponse(url=link.original_url, status_code=status.HTTP_302_FOUND)

    except ShortenerException as e:
        # Handles UrlNotFoundError (HTTP 404, including expired links)
        logger.warning(f"Redirect failed for code {code}: {e.detail}")

        # When a redirect fails, we return a standard 404 APIResponse in the body
        # Note: The status code for the route will be 404, but the body must follow APIResponse format
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=APIResponse(status="failure", message=e.detail).model_dump()
        )

    except Exception as e:
        logger.exception("Internal Server Error during redirect attempt.")
        # Catch unexpected errors (HTTP 500)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=APIResponse(status="failure", message="Internal server error.").model_dump()
        )