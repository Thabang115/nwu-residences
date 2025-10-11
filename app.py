import streamlit as st
import sqlite3
import pandas as pd
import os
from PIL import Image

# --- CONFIG ---
DB = "residences.db"
IMAGE_DIR = "images"
os.makedirs(IMAGE_DIR, exist_ok=True)

st.set_page_config(page_title="🏠 NWU Off-Campus Residences", layout="wide")

# --- DATABASE FUNCTIONS ---
def get_listings():
    conn = sqlite3.connect(DB)
    df = pd.read_sql_query("SELECT * FROM listings", conn)
    conn.close()
    return df

def get_images(listing_id):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("SELECT file_path FROM images WHERE listing_id=?", (listing_id,))
    result = cur.fetchall()
    conn.close()
    return [r[0] for r in result]

def insert_listing(title, address, description, price, bedrooms, contact):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute(
        """INSERT INTO listings (title, address, description, price_per_month, bedrooms, contact)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (title, address, description, price, bedrooms, contact)
    )
    conn.commit()
    listing_id = cur.lastrowid
    conn.close()
    return listing_id

def insert_image(listing_id, file_path):
    conn = sqlite3.connect(DB)
    conn.execute("INSERT INTO images (listing_id, file_path) VALUES (?, ?)", (listing_id, file_path))
    conn.commit()
    conn.close()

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

# --- CUSTOM CSS ---
st.markdown("""
    <style>
    body {
        background-color: #faf9ff;
    }
    .main {
        background-color: #faf9ff;
    }
    h1, h2, h3 {
        color: #4B0082;
    }
    .stButton>button {
        background-color: #4B0082;
        color: white;
        border-radius: 10px;
        font-weight: bold;
        padding: 8px 16px;
    }
    .stButton>button:hover {
        background-color: #9370DB;
        color: #fff;
    }
    .residence-card {
        background-color: #fff;
        border: 1px solid #ddd;
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 20px;
        box-shadow: 2px 2px 10px rgba(0,0,0,0.1);
    }
    </style>
""", unsafe_allow_html=True)

# --- HEADER ---
st.markdown("<h1 style='text-align:center;'>🏠 NWU Off-Campus Residences</h1>", unsafe_allow_html=True)
st.markdown("<hr style='border: 1px solid #4B0082;'>", unsafe_allow_html=True)

# --- SIDEBAR NAVIGATION ---
menu = st.sidebar.radio("Navigation", ["🏡 Student View", "🔐 Admin View"])

# ===========================
# 🧑‍🎓 STUDENT VIEW
# ===========================
if menu == "🏡 Student View":
    listings = get_listings()
    if listings.empty:
        st.info("No residences available yet. Please check again later.")
    else:
        for _, row in listings.iterrows():
            st.markdown(f"<div class='residence-card'><h3>🏘 {row['title']}</h3>", unsafe_allow_html=True)

            # Display multiple images
            images = get_images(row['id'])
            if images:
                cols = st.columns(len(images))
                for i, path in enumerate(images):
                    with cols[i]:
                        if os.path.exists(path):
                            st.image(path, width=220)
                        else:
                            st.image("https://via.placeholder.com/220x180.png?text=No+Image")
            else:
                st.image("https://via.placeholder.com/300x200.png?text=No+Images")

            st.markdown(f"""
            *📍 Address:* {row['address']}  
            *💰 Price:* R{row['price_per_month']}/month  
            *🛏 Bedrooms:* {row['bedrooms']}  
            *📧 Contact:* {row['contact']}  
            *📝 Description:* {row['description']}
            """)

            # Application form
            with st.expander("📩 Apply for this residence"):
                name = st.text_input("Full Name", key=f"name_{row['id']}")
                student_number = st.text_input("Student Number", key=f"student_number_{row['id']}")
                email = st.text_input("Email", key=f"email_{row['id']}")
                phone = st.text_input("Phone", key=f"phone_{row['id']}")
                message = st.text_area("Message", key=f"msg_{row['id']}")
                if st.button("Submit Application", key=f"apply_{row['id']}"):
                    insert_application(row['id'], name, student_number, email, phone, message)
                    st.success("✅ Application submitted!")

            # Rating section
            with st.expander("⭐ Rate this residence"):
                student_name = st.text_input("Your Name", key=f"rname_{row['id']}")
                score = st.slider("Rating (1–5)", 1, 5, 3, key=f"rscore_{row['id']}")
                comment = st.text_area("Comment", key=f"rcomment_{row['id']}")
                if st.button("Submit Rating", key=f"rate_{row['id']}"):
                    add_rating(row['id'], student_name, score, comment)
                    st.success("🎉 Thank you for your feedback!")

            st.markdown("</div>", unsafe_allow_html=True)

# ===========================
# 🔐 ADMIN VIEW
# ===========================
else:
    st.subheader("🔐 Admin Login")
    admin_password = st.text_input("Enter admin password:", type="password")
    if admin_password == "nwu123":
        st.success("Access granted ✅")

        st.markdown("### ➕ Add New Residence")
        title = st.text_input("Residence Title")
        address = st.text_input("Address")
        description = st.text_area("Description")
        price = st.number_input("Price per Month (R)", min_value=0.0)
        bedrooms = st.number_input("Number of Bedrooms", min_value=1, step=1)
        contact = st.text_input("Contact Email/Phone")

        uploaded_files = st.file_uploader("Upload Residence Images (you can select multiple)", accept_multiple_files=True, type=["jpg", "jpeg", "png"])
        
        if st.button("Add Residence"):
            if title and address:
                listing_id = insert_listing(title, address, description, price, bedrooms, contact)
                if uploaded_files:
                    for file in uploaded_files:
                        save_path = os.path.join(IMAGE_DIR, file.name)
                        with open(save_path, "wb") as f:
                            f.write(file.getbuffer())
                        insert_image(listing_id, save_path)
                st.success(f"🏠 {title} added successfully with {len(uploaded_files)} images!")
            else:
                st.warning("Please fill all required fields.")
    else:
        st.warning("Enter the correct admin password to continue.")