import os
from dotenv import load_dotenv

# Load variables from the .env file
load_dotenv()

DATABASE_URL: str = os.getenv("DATABASE_URL")
# TTL for bonus feature (default 24 hours = 86400 seconds)
LINK_TTL_SECONDS: int = int(os.getenv("LINK_TTL_SECONDS", 86400))