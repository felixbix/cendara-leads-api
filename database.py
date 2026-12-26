import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import text
from sqlmodel import create_engine


# Load the .env file beside this module without overriding variables already
# supplied by the shell, CI environment, or test runner.
env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path, override=False)

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError(
        "DATABASE_URL is missing. Create a .env file using .env.example."
    )

engine = create_engine(
    DATABASE_URL,
    echo=False,
    pool_pre_ping=True,
)


if __name__ == "__main__":
    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            print("Database connection successful!")
            print("Test result:", result.scalar())
    except Exception as error:  # CLI diagnostic: show the connection failure.
        print("Database connection failed.")
        print("Error:", error)
