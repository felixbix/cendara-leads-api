
import os
from pathlib import Path
from dotenv import load_dotenv
from sqlmodel import create_engine
from sqlalchemy import text


# Locate the .env file beside database.py
env_path = Path(__file__).resolve().parent / ".env"

# Load the correct environment file
load_dotenv(dotenv_path=env_path, override=True)

# Retrieve the database URL
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL is missing from .env")

# Create the database engine
engine = create_engine(
    DATABASE_URL,
    echo=False,
    pool_pre_ping=True
)


# Test the database connection
if __name__ == "__main__":
    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))

            print("Database connection successful!")
            print("Test result:", result.scalar())

    except Exception as error:
        print("Database connection failed.")
        print("Error:", error)
