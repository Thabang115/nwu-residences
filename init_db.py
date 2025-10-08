import sqlite3
from pathlib import Path

DB = Path("residences.db")

def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS listings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        address TEXT,
        description TEXT,
        price_per_month REAL,
        bedrooms INTEGER,
        contact TEXT,
        image_path TEXT
    )""")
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
    )""")
    c.execute("""
    CREATE TABLE IF NOT EXISTS ratings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        listing_id INTEGER,
        student_name TEXT,
        score INTEGER CHECK(score>=1 AND score<=5),
        comment TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (listing_id) REFERENCES listings(id)
    )""")
    conn.commit()
    # Seed initial residence
    c.execute("SELECT count(*) FROM listings")
    if c.fetchone()[0] == 0:
        c.execute("""INSERT INTO listings (title,address,description,price_per_month,bedrooms,contact,image_path)
        VALUES (?, ?, ?, ?, ?, ?, ?)""",
        ("Parkview Student Flat",
         "13 Park Rd, Potchefstroom",
         "Furnished 2-bed flat 5 min from campus. Shared kitchen, Wi-Fi available.",
         3200.0, 2, "owner@example.com", "images/parkview.jpg"))
        conn.commit()
    conn.close()
    print("✅ Database created successfully: residences.db")

if __name__ == "__main__":
    init_db()