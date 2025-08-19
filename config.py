import os
from dotenv import load_dotenv
from pathlib import Path
import sentry_sdk


# Define the path to the .env file and token file
env_path = Path(__file__).resolve().parent / '.env'
token_path = Path(__file__).resolve().parent / '.token'

# Load environment variables from .env file
load_dotenv(dotenv_path=env_path)

# Secret Key
SECRET_KEY: str = os.getenv("SECRET_KEY")
if not SECRET_KEY:
    raise ValueError(
        "The SECRET_KEY environment variable is not defined."
        "Please check your settings and .env file."
    )

# Database
DATABASE_URL: str = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError(
        "The DATABASE_URL environment variable is not defined."
        "Please check your settings and .env file."
    )

# Sentry
SENTRY_DSN: str = os.getenv("SENTRY_DSN")


def init_sentry():
    """Initialize Sentry for error tracking."""
    if SENTRY_DSN:
        sentry_sdk.init(
            dsn=SENTRY_DSN,
            debug=False,
            traces_sample_rate=1.0,
            environment=os.getenv("SENTRY_ENVIRONMENT", "production"),
            send_default_pii=True
        )
    else:
        print("SENTRY_DSN is not set. Sentry will not be initialized.")


# Token
TOKEN_FILE = Path(token_path).expanduser()
ACCESS_TOKEN_EXPIRE_MINUTES: int = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES"))
if not ACCESS_TOKEN_EXPIRE_MINUTES:
    raise ValueError(
        "The ACCESS_TOKEN_EXPIRE_MINUTES environment variable is not defined."
        "Please check your settings and .env file."
    )
ALGORITHM: str = "HS256"
