import random
import string

ALPHABET = string.ascii_letters + string.digits  # a-z, A-Z, 0-9 [cite: 531]
CODE_LENGTH = 6

def generate_short_code(length: int = CODE_LENGTH) -> str:
    """Generates a random short code using Base62 characters."""
    return ''.join(random.choices(ALPHABET, k=length))