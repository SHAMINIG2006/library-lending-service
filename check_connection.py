
from database.connection import (
    get_connection,
    initialize_database,
    DEFAULT_DATABASE_PATH
)

# Initialize database
initialize_database()

print("Database initialized successfully!")
print("Database file:", DEFAULT_DATABASE_PATH)

# Verify database tables and foreign keys
connection = get_connection()

tables = connection.execute(
    """
    SELECT name
    FROM sqlite_master
    WHERE type = 'table'
    ORDER BY name
    """
).fetchall()

print("\nDatabase tables:")

for table in tables:
    print("-", table["name"])

foreign_keys = connection.execute(
    "PRAGMA foreign_keys"
).fetchone()[0]

print("\nForeign keys:", foreign_keys)

connection.close()
