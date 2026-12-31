
import sqlite3

# Create temporary in-memory database
connection = sqlite3.connect(":memory:")

# Enable foreign key support
connection.execute("PRAGMA foreign_keys = ON")

# Read SQL schema
with open("database/schema.sql", "r") as file:
    schema = file.read()

# Create database tables
connection.executescript(schema)

# Display table names
query = """
SELECT name
FROM sqlite_master
WHERE type = 'table'
ORDER BY name;
"""

tables = connection.execute(query).fetchall()

print("Database tables:")

for table in tables:
    print("-", table[0])

# Verify TEXT-based loan ID
connection.execute(
    """
    INSERT INTO books (isbn, title, author)
    VALUES (?, ?, ?)
    """,
    ("B001", "Python", "John Smith")
)

connection.execute(
    """
    INSERT INTO copies (copy_id, isbn, is_available)
    VALUES (?, ?, ?)
    """,
    ("B001-C1", "B001", 0)
)

connection.execute(
    """
    INSERT INTO loans
    (loan_id, copy_id, borrower_name, due_date, returned)
    VALUES (?, ?, ?, ?, ?)
    """,
    ("L0001", "B001-C1", "Shamini", "2027-01-14", 0)
)

loan_id = connection.execute(
    "SELECT loan_id FROM loans"
).fetchone()[0]

print("\nLoan ID test:", loan_id)

print("\nSchema created successfully!")

connection.close()
