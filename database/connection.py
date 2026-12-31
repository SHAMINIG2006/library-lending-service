
from pathlib import Path
import sqlite3


# Folder containing this Python file
DATABASE_DIR = Path(__file__).resolve().parent

# Default SQLite database file
DEFAULT_DATABASE_PATH = DATABASE_DIR / "library.db"

# SQL schema file
SCHEMA_PATH = DATABASE_DIR / "schema.sql"


def get_connection(db_path=None):
    """
    Create and return a SQLite database connection.
    """

    if db_path is None:
        db_path = DEFAULT_DATABASE_PATH

    db_path = str(db_path)

    # Create the parent folder if it does not exist.
    if db_path != ":memory:":
        Path(db_path).parent.mkdir(
            parents=True,
            exist_ok=True
        )

    connection = sqlite3.connect(
        db_path,
        timeout=10.0
    )

    # Return rows that can be accessed by column name.
    connection.row_factory = sqlite3.Row

    # Enable foreign key validation for this connection.
    connection.execute("PRAGMA foreign_keys = ON")

    # Wait up to 10 seconds if another connection is writing.
    connection.execute("PRAGMA busy_timeout = 10000")

    return connection


def initialize_database(db_path=None):
    """
    Create database tables using schema.sql.
    """

    connection = get_connection(db_path)

    try:
        with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
            schema = file.read()

        connection.executescript(schema)
        connection.commit()

    finally:
        connection.close()
