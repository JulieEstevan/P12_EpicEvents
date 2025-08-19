import os
import sys

# Ensure the project root is accessible
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


def initialize_database():
    """Initialize the database by importing all models."""
    # Import engine
    from .database import engine
    # Import Base from models
    from models.base import Base
    # Import all models to ensure they are registered
    from models.user import User, UserRole  # noqa: F401
    from models.client import Client  # noqa: F401
    from models.contract import Contract  # noqa: F401
    from models.event import Event  # noqa: F401

    try:
        # Create all tables in the database
        Base.metadata.create_all(bind=engine)
        print("Database initialized successfully.")
    except Exception as e:
        print(f"An error occurred while initializing the database: {e}")


if __name__ == "__main__":
    initialize_database()
