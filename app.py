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

# --- DATABASE SETUP ---
def get_listings():
    conn = sqlite3.connect(DB)
    df = pd.read_sql_query("SELECT * FROM listings", conn)
    conn.close()
    return df

def insert_listing(title, address, description, price, bedrooms, contact, image_path):
    conn = sqlite3.connect(DB)
    conn.execute(
        """INSERT INTO listings (title, address, description, price_per_month, bedrooms, contact, image_path)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (title, address, description, price, bedrooms, contact, image_path)
    )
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

# --- APP HEADER ---
st.markdown("<h1 style='text-align:center;'>🏠 NWU Off-Campus Residences Portal</h1>", unsafe_allow_html=True)
st.markdown("<hr>", unsafe_allow_html=True)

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
            st.markdown("### 🏘 " + row['title'])
            cols = st.columns([1, 2])
            with cols[0]:
                if row['image_path'] and os.path.exists(row['image_path']):
                    st.image(row['image_path'], width=220)
                else:
                    st.image("https://via.placeholder.com/220x180.png?text=No+Image", width=220)

            with cols[1]:
                st.markdown(f"📍 Address:** {row['address']}")
                st.markdown(f"💰 Price:** R{row['price_per_month']}/month")
                st.markdown(f"🛏 Bedrooms:** {row['bedrooms']}")
                st.markdown(f"📧 Contact:** {row['contact']}")
                st.markdown(f"📝 Description:** {row['description']}")
            
            # --- Application form ---
            with st.expander("📩 Apply for this residence"):
                name = st.text_input("Full Name", key=f"name_{row['id']}")
                student_number = st.text_input("Student Number", key=f"student_number_{row['id']}")
                email = st.text_input("Email", key=f"email_{row['id']}")
                phone = st.text_input("Phone Number", key=f"phone_{row['id']}")
                message = st.text_area("Message", key=f"message_{row['id']}")
                if st.button("Submit Application", key=f"apply_{row['id']}"):
                    insert_application(row['id'], name, student_number, email, phone, message)
                    st.success("✅ Your application has been submitted successfully!")

            # --- Rating section ---
            with st.expander("⭐ Rate this residence"):
                student_name = st.text_input("Your Name", key=f"rname_{row['id']}")
                score = st.slider("Rating (1-5)", 1, 5, 3, key=f"rscore_{row['id']}")
                comment = st.text_area("Comment", key=f"rcomment_{row['id']}")
                if st.button("Submit Rating", key=f"rate_{row['id']}"):
                    add_rating(row['id'], student_name, score, comment)
                    st.success("🎉 Thank you for your feedback!")
            st.markdown("---")

# ===========================
# 🔐 ADMIN VIEW
# ===========================
else:
    st.subheader("🔐 Admin Login")

    admin_password = st.text_input("Enter admin password:", type="password")
    if admin_password == "nwu123":  # You can change this password
        st.success("Access granted ✅")
        st.markdown("### ➕ Add New Residence Listing")

        title = st.text_input("Residence Title")
        address = st.text_input("Address")
        description = st.text_area("Description")
        price = st.number_input("Price per Month (R)", min_value=0.0)
        bedrooms = st.number_input("Number of Bedrooms", min_value=1, step=1)
        contact = st.text_input("Contact Email/Phone")

        uploaded_file = st.file_uploader("Upload Residence Image", type=["jpg", "jpeg", "png"])
        image_path = ""

        if uploaded_file:
            image_path = os.path.join(IMAGE_DIR, uploaded_file.name)
            with open(image_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            st.image(Image.open(uploaded_file), caption="Preview", width=250)

        if st.button("Add Residence"):
            insert_listing(title, address, description, price, bedrooms, contact, image_path)
            st.success(f"🏠 {title} added successfully!")
    else:
        st.warning("Enter the correct admin password to continue.")