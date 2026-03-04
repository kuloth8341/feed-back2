import streamlit as st
import pandas as pd
from datetime import datetime
import os
from streamlit_gsheets import GSheetsConnection

# ---------------- PAGE CONFIG ----------------
st.set_page_config(page_title="Workshop Feedback", page_icon="⭐", layout="centered")

# ---------------- CUSTOM CSS ----------------
st.markdown("""
<style>
body {
    background-color: #0f172a;
}
h1, h2, h3 {
    color: #00ffcc;
    text-align: center;
}
.stButton>button {
    background-color: #00ffcc;
    color: black;
    border-radius: 10px;
    height: 3em;
    width: 100%;
    font-size: 18px;
}
</style>
""", unsafe_allow_html=True)

# ---------------- POSTER IMAGE ----------------
# Check if the image exists to prevent crashes if it's missing on GitHub
if os.path.exists("workshop_poster.jpg"):
    st.image("workshop_poster.jpg", width="stretch")
else:
    st.info("Workshop Feedback Form")

st.title("⭐ Workshop Feedback Form")
st.subheader("Web App Development using Streamlit")
st.markdown("---")

# ---------------- STAR RATING FUNCTION ----------------
def star_rating(label, key):
    if f"rating_{key}" not in st.session_state:
        st.session_state[f"rating_{key}"] = 0
    
    # Inject CSS for star rating only once
    if "css_injected" not in st.session_state:
        st.markdown("""
        <style>
        .star-container {
            display: flex;
            gap: 15px;
            justify-content: center;
            padding: 15px;
            background: rgba(255, 255, 255, 0.05);
            border-radius: 12px;
            margin-bottom: 20px;
        }
        .star-item {
            cursor: pointer;
            font-size: 45px;
            transition: all 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275);
            user-select: none;
        }
        .star-item:hover {
            transform: scale(1.2) rotate(5deg);
        }
        .star-filled {
            background: linear-gradient(135deg, #ffd700 0%, #ffaa00 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            filter: drop-shadow(0 0 8px rgba(255, 215, 0, 0.5));
        }
        .star-empty {
            color: transparent;
            -webkit-text-stroke: 1.5px #475569;
        }
        </style>
        """, unsafe_allow_html=True)
        st.session_state.css_injected = True

    st.write(f"**{label}**")
    cols = st.columns(5)
    for i in range(5):
        with cols[i]:
            is_filled = i < st.session_state[f"rating_{key}"]
            star_class = "star-filled" if is_filled else "star-empty"
            if st.button("★", key=f"star_{key}_{i}", help=f"Rate {i+1}"):
                st.session_state[f"rating_{key}"] = i + 1
                st.rerun()
            st.markdown(f'<div class="star-item {star_class}" style="text-align: center; margin-top: -45px; pointer-events: none;">★</div>', unsafe_allow_html=True)
    
    return st.session_state[f"rating_{key}"]

# ---------------- FEEDBACK FORM ----------------
with st.form("feedback_form"):
    name = st.text_input("Full Name", placeholder="Enter your name")
    dept = st.text_input("Department", placeholder="Your department")
    college = st.text_input("College Name", placeholder="Full college name")
    contact = st.text_input("Contact Number", placeholder="10-digit mobile number")
    email = st.text_input("Email ID", placeholder="yourname@gmail.com")
    
    st.write("---")
    r1 = star_rating("1. How was the content delivery?", "q1")
    r2 = star_rating("2. How useful was the hands-on session?", "q2")
    r3 = star_rating("3. Rate the speaker's knowledge.", "q3")
    r4 = star_rating("4. Overall experience of the workshop.", "q4")
    
    comments = st.text_area("Additional Comments (Optional)", placeholder="Tell us more...")
    
    submit_button = st.form_submit_button("Submit Feedback")

# ---------------- SUBMISSION LOGIC ----------------
if submit_button:
    if not name or not dept or not college or not contact or not email:
        st.error("Please fill in all required fields!")
    elif r1 == 0 or r2 == 0 or r3 == 0 or r4 == 0:
        st.warning("Please provide ratings for all questions!")
    else:
        # Prepare Data
        new_data = {
            'Timestamp': [datetime.now().strftime("%Y-%m-%d %H:%M:%S")],
            'Name': [name],
            'Department': [dept],
            'College': [college],
            'Contact': [contact],
            'Email': [email],
            'Q1_Content': [r1],
            'Q2_HandsOn': [r2],
            'Q3_Speaker': [r3],
            'Q4_Overall': [r4],
            'Comments': [comments]
        }
        df_new = pd.DataFrame(new_data)

        try:
            # Connect to Google Sheets
            conn = st.connection("gsheets", type=GSheetsConnection)
            
            # Read existing data (to avoid overwriting header)
            try:
                existing_data = conn.read(ttl=0)
                updated_df = pd.concat([existing_data, df_new], ignore_index=True)
            except:
                updated_df = df_new

            # Update Google Sheet
            conn.update(data=updated_df)
            
            st.success(f"Thank you {name}! Your feedback has been sent successfully.")
            st.balloons()
            
            # Clear ratings
            for k in ["rating_q1", "rating_q2", "rating_q3", "rating_q4"]:
                st.session_state[k] = 0
                
        except Exception as e:
            st.error(f"Error saving to Google Sheets: {e}")
            st.info("Check your Streamlit Secrets for Google Sheets connection.")

# ---------------- FOOTER ----------------
st.markdown("---")
st.caption("Developed for Workshop Feedback 2026")
