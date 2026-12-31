
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS books (
    isbn TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    author TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS copies (
    copy_id TEXT PRIMARY KEY,
    isbn TEXT NOT NULL,
    is_available INTEGER NOT NULL DEFAULT 1
        CHECK (is_available IN (0, 1)),

    FOREIGN KEY (isbn)
        REFERENCES books(isbn)
        ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS loans (
    loan_id TEXT PRIMARY KEY,
    copy_id TEXT NOT NULL,
    borrower_name TEXT NOT NULL,
    due_date TEXT NOT NULL,
    returned INTEGER NOT NULL DEFAULT 0
        CHECK (returned IN (0, 1)),

    FOREIGN KEY (copy_id)
        REFERENCES copies(copy_id)
        ON DELETE RESTRICT
);

CREATE UNIQUE INDEX IF NOT EXISTS
idx_one_active_loan_per_copy
ON loans(copy_id)
WHERE returned = 0;

CREATE INDEX IF NOT EXISTS idx_books_title
ON books(title);

CREATE INDEX IF NOT EXISTS idx_copies_isbn
ON copies(isbn);

CREATE INDEX IF NOT EXISTS idx_loans_copy_id
ON loans(copy_id);
