from fastapi import FastAPI
import uvicorn
import logging
from app.routers import urls

# Basic logging setup
logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title="AUT URL Shortener API",
    description="Midterm project for Back-end Software Engineering Course.",
    version="1.0.0",
)

# Include the main router
# Note: The redirect route is defined with a different prefix in the router itself
app.include_router(urls.router)


# Main server command
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)