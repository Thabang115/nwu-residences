import sqlite3
from pathlib import Path

DB = Path("residences.db")

def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    # Residences
    c.execute("""
    CREATE TABLE IF NOT EXISTS listings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        address TEXT,
        description TEXT,
        price_per_month REAL,
        bedrooms INTEGER,
        contact TEXT
    )
    """)

    # Applications
    c.execute("""
    CREATE TABLE IF NOT EXISTS applications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        listing_id INTEGER,
        student_name TEXT,
        student_number TEXT,
        email TEXT,
        phone TEXT,
        message TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (listing_id) REFERENCES listings(id)
    )
    """)

    # Ratings
    c.execute("""
    CREATE TABLE IF NOT EXISTS ratings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        listing_id INTEGER,
        student_name TEXT,
        score INTEGER CHECK(score>=1 AND score<=5),
        comment TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (listing_id) REFERENCES listings(id)
    )
    """)

    # Images (new table)
    c.execute("""
    CREATE TABLE IF NOT EXISTS images (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        listing_id INTEGER,
        file_path TEXT,
        FOREIGN KEY (listing_id) REFERENCES listings(id)
    )
    """)

    conn.commit()
    print("✅ Database initialized successfully (with multi-image support).")
    conn.close()

if __name__ == "__main__":
    init_db()