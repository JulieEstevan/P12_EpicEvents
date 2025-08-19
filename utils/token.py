import jwt
from jwt import ExpiredSignatureError, InvalidTokenError
from datetime import datetime, timezone, timedelta
from rich.console import Console
import sentry_sdk

from config import SECRET_KEY, ALGORITHM, TOKEN_FILE, ACCESS_TOKEN_EXPIRE_MINUTES
from models.user import User
from database.database import get_db


console = Console()


def create_token(data: dict) -> None:
    """Create a JWT token with the given data."""
    # Check if the token file already exists and remove it
    if TOKEN_FILE.exists():
        TOKEN_FILE.unlink()

    # Create a new token
    token = jwt.encode({
        "email": data.email,
        "password": data.hashed_password,
        "role": data.role,
        "exp": datetime.now(timezone.utc)+timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        }, SECRET_KEY, algorithm=ALGORITHM)
    # Write the token to the file
    with open(TOKEN_FILE, 'w') as token_file:
        token_file.write(token)


def load_token() -> str:
    """Load the JWT token from a file."""
    # Check if the token file exists
    if not TOKEN_FILE.exists():
        raise Exception("You must log in first.")
    # Read the token from the file
    with open(TOKEN_FILE, 'r') as token_file:
        token = token_file.read().strip()
    # Check if the token is empty
    if not token:
        raise Exception("Token file is empty. You must log in first.")
    return token


def decode_token(token: str) -> dict:
    """Decode the JWT token and return its payload."""
    # Decode the token and handle exceptions
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except ExpiredSignatureError:
        TOKEN_FILE.unlink(missing_ok=True)  # Clear token file if expired
        raise Exception("Token has expired. Please log in again.")
    except InvalidTokenError:
        raise Exception("Invalid token. Please log in again.")


def clear_token() -> None:
    """Clear the JWT token by deleting the token file."""
    # Check if the token file exists and remove it
    if TOKEN_FILE.exists():
        TOKEN_FILE.unlink()
    else:
        raise Exception("No token file found to clear.")


def get_current_user() -> dict:
    """Get the current user from the token."""
    # Load and decode the token to get the user information
    token = load_token()
    user = decode_token(token)
    db = next(get_db())
    employee = db.query(User).filter(User.email == user['email']).first()
    return employee


def is_logged_in():
    """Check if the user is logged in by verifying the token."""
    # Attempt to load and decode the token
    try:
        token = load_token()
        decode_token(token)
        return True
    except Exception as e:
        console.print(f"[red]Error:[/red] {e}")
        sentry_sdk.capture_exception(e)
        return False
