import streamlit as st
import sqlite3
import pandas as pd
from pathlib import Path

DB = "residences.db"

# --- Database Helpers ---
def init_db():
    if not Path(DB).exists():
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

        # Seed default residences
        default_listings = [
            ("Parkview Student Flat",
             "13 Park Rd, Potchefstroom",
             "Furnished 2-bed flat 5 min from campus. Shared kitchen, Wi-Fi available.",
             3200.0, 2, "owner@example.com", "images/parkview.jpg"),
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

        for l in default_listings:
            c.execute("""
            INSERT INTO listings (title,address,description,price_per_month,bedrooms,contact,image_path)
            VALUES (?, ?, ?, ?, ?, ?, ?)""", l)
        conn.commit()
        conn.close()
        print("✅ Database created successfully with 4 default residences.")

def get_listings():
    conn = sqlite3.connect(DB)
    df = pd.read_sql_query("SELECT * FROM listings", conn)
    conn.close()
    return df

def insert_application(listing_id, name, student_number, email, phone, message):
    conn = sqlite3.connect(DB)
    conn.execute("""
        INSERT INTO applications (listing_id, student_name, student_number, email, phone, message)
        VALUES (?, ?, ?, ?, ?, ?)""",
        (listing_id, name, student_number, email, phone, message))
    conn.commit()
    conn.close()

def add_rating(listing_id, student_name, score, comment):
    conn = sqlite3.connect(DB)
    conn.execute("""
        INSERT INTO ratings (listing_id, student_name, score, comment)
        VALUES (?, ?, ?, ?)""", (listing_id, student_name, score, comment))
    conn.commit()
    conn.close()

def get_average_rating(listing_id):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT AVG(score) FROM ratings WHERE listing_id=?", (listing_id,))
    avg = c.fetchone()[0]
    conn.close()
    return round(avg, 2) if avg else "No ratings yet"

# --- Initialize database if missing ---
init_db()

# --- Streamlit UI ---
st.set_page_config(page_title="NWU Off-Campus Residences", page_icon="🏠", layout="wide")

# --- Mode selector ---
mode = st.radio("Select View:", ["Student View", "Admin View"])

# --- STUDENT VIEW ---
if mode == "Student View":
    st.title("🏠 NWU Off-Campus Residences")
    st.caption("View, apply for, and rate student accommodations near NWU.")

    listings = get_listings()
    if listings.empty:
        st.warning("No residences found in the database.")
    else:
        for _, row in listings.iterrows():
            st.markdown("---")
            st.subheader(f"🏡 {row['title']}")
            st.text(f"📍 Address: {row['address']}")
            st.text(f"💰 Price: R{row['price_per_month']}/month | 🛏 Bedrooms: {row['bedrooms']}")
            st.text(f"📧 Contact: {row['contact']}")
            st.write(row['description'])
            st.text("✨ Amenities: 🧊 Fridge | 🔌 Microwave | 📶 Wi-Fi | 🚿 Private Bathroom | 🪑 Study Desk")
            avg_rating = get_average_rating(row['id'])
            st.text(f"⭐ Average Rating: {avg_rating}")

            # --- Apply section ---
            with st.expander("📩 Apply for this residence"):
                name = st.text_input("Full Name", key=f"name_{row['id']}")
                student_number = st.text_input("Student Number", key=f"student_number_{row['id']}")
                email = st.text_input("Email", key=f"email_{row['id']}")
                phone = st.text_input("Phone Number", key=f"phone_{row['id']}")
                message = st.text_area("Message", key=f"message_{row['id']}")
                if st.button("Submit Application", key=f"apply_{row['id']}"):
                    if name and student_number and email:
                        insert_application(row['id'], name, student_number, email, phone, message)
                        st.success("✅ Your application has been submitted successfully!")
                    else:
                        st.warning("Please fill in your name, student number, and email.")

            # --- Rating section ---
            with st.expander("⭐ Rate this residence"):
                student_name = st.text_input("Your Name", key=f"rname_{row['id']}")
                score = st.slider("Rating (1-5)", 1, 5, 3, key=f"rscore_{row['id']}")
                comment = st.text_area("Comment", key=f"rcomment_{row['id']}")
                if st.button("Submit Rating", key=f"rate_{row['id']}"):
                    if student_name:
                        add_rating(row['id'], student_name, score, comment)
                        st.success("Thank you for your feedback!")
                    else:
                        st.warning("Please enter your name before submitting.")

# --- ADMIN VIEW ---
elif mode == "Admin View":
    st.header("🔑 Admin Panel")
    
    # --- Password check ---
    ADMIN_PASSWORD = "nwuAdmin123"
    password = st.text_input("Enter Admin Password:", type="password")
    
    if password != ADMIN_PASSWORD:
        st.warning("⚠ Incorrect password. Access denied.")
        st.stop()  # Stop execution if password is wrong

    # --- Section 1: Add New Residence ---
    st.subheader("🏢 Add New Residence")
    with st.form("add_residence_form"):
        title = st.text_input("Residence Title")
        address = st.text_input("Address")
        description = st.text_area("Description")
        price = st.number_input("Price per Month (R)", min_value=0.0, value=1000.0, step=100.0)
        bedrooms = st.number_input("Number of Bedrooms", min_value=1, value=1, step=1)
        contact = st.text_input("Contact Email or Phone")
        image_path = st.text_input("Image Path (optional)")
        submit = st.form_submit_button("Add Residence")
        if submit:
            if title and address:
                conn = sqlite3.connect(DB)
                conn.execute("""
                    INSERT INTO listings (title, address, description, price_per_month, bedrooms, contact, image_path)
                    VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (title, address, description, price, bedrooms, contact, image_path))
                conn.commit()
                conn.close()
                st.success(f"✅ Residence '{title}' added successfully!")
            else:
                st.warning("Please enter at least a title and address.")

    st.markdown("---")

    # --- Section 2: View Student Applications ---
    st.subheader("📄 Student Applications")
    conn = sqlite3.connect(DB)
    applications = pd.read_sql_query("SELECT * FROM applications", conn)
    conn.close()
    if applications.empty:
        st.info("No applications submitted yet.")
    else:
        st.dataframe(applications)

    st.markdown("---")

    # --- Section 3: View Ratings ---
    st.subheader("⭐ Ratings")
    conn = sqlite3.connect(DB)
    ratings = pd.read_sql_query("SELECT * FROM ratings", conn)
    conn.close()
    if ratings.empty:
        st.info("No ratings submitted yet.")
    else:
        st.dataframe(ratings)    # --- Section 2: View Student Applications ---
    st.subheader("📄 Student Applications")
    conn = sqlite3.connect(DB)
    applications = pd.read_sql_query("SELECT * FROM applications", conn)
    conn.close()
    if applications.empty:
        st.info("No applications submitted yet.")
    else:
        st.dataframe(applications)

    st.markdown("---")

    # --- Section 3: View Ratings ---
    st.subheader("⭐ Ratings")
    conn = sqlite3.connect(DB)
    ratings = pd.read_sql_query("SELECT * FROM ratings", conn)
    conn.close()
    if ratings.empty:
        st.info("No ratings submitted yet.")
    else:
        st.dataframe(ratings)

st.markdown("---")
st.info("Built with ❤ using Streamlit and SQLite | NWU Off-Campus Residences Project")