import sqlite3

conn = sqlite3.connect("residences.db")

listings = [
    ("Varsity View Apartments",
     "15 Hoffman St, Potchefstroom",
     "Modern student apartments near NWU. Private rooms, shared lounge, free Wi-Fi and study area.",
     4100.0, 1, "landlord@varsityview.co.za", "images/varsityview.jpg"),

    ("Campus Corner Flats",
     "5 Steve Biko Ave, Potchefstroom",
     "Fully furnished flats with gym access and laundry. Walking distance from NWU main gate.",
     3700.0, 2, "info@campuscorner.co.za", "images/campuscorner.jpg"),

    ("Oak Residences",
     "21 Meyer St, Potchefstroom",
     "Quiet environment ideal for postgraduate students. Includes parking, fridge, microwave and fast Wi-Fi.",
     4500.0, 1, "oakresidences@nwuaccom.co.za", "images/oak.jpg")
]

for l in listings:
    conn.execute("""
    INSERT INTO listings (title,address,description,price_per_month,bedrooms,contact,image_path)
    VALUES (?, ?, ?, ?, ?, ?, ?)""", l)

conn.commit()
conn.close()
print("✅ 3 new residences added!")