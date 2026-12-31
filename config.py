
import os

# Supported values: "memory" or "sqlite"
STORAGE_BACKEND = os.getenv(
    "LIBRARY_STORAGE",
    "sqlite"
).strip().lower()

# Optional custom database file path
DATABASE_PATH = os.getenv(
    "LIBRARY_DATABASE_PATH"
)

if STORAGE_BACKEND not in ("memory", "sqlite"):
    raise ValueError(
        "LIBRARY_STORAGE must be either 'memory' or 'sqlite'"
    )
