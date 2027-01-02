import os
from dotenv import load_dotenv

load_dotenv()


def _required(name: str, min_length: int) -> str:
    value = os.getenv(name, "")
    if len(value) < min_length:
        raise RuntimeError(f"{name} must be set and contain at least {min_length} characters")
    return value


# Значений по умолчанию нет намеренно: лучше не запуститься, чем работать с известным секретом
JWT_SECRET = _required("JWT_SECRET", 32)
ADMIN_API_KEY = _required("ADMIN_API_KEY", 32)
ALGORITHM = "HS256"
