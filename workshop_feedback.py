import streamlit as st
import pandas as pd
import os
from datetime import datetime

st.set_page_config(page_title="Workshop Feedback", layout="centered")

st.title("⭐ Workshop Feedback Form")

# ------------------ STAR RATING FUNCTION ------------------ #

def star_rating(label, key):
    st.markdown(f"### {label}")

    if key not in st.session_state:
        st.session_state[key] = 0

    cols = st.columns(5)

    for i in range(5):
        if i < st.session_state[key]:
            star = "⭐"
        else:
            star = "☆"

        if cols[i].button(star, key=f"{key}_{i}"):
            st.session_state[key] = i + 1

    return st.session_state[key]

# ------------------ FORM ------------------ #

with st.form("feedback_form"):

    name = st.text_input("👤 Name")
    department = st.text_input("🏫 Department")
    college = st.text_input("🎓 College Name")
    contact = st.text_input("📱 Contact Number")
    email = st.text_input("📧 Email ID")

    st.markdown("---")

    content_rating = star_rating("1. How was the content delivery?", "q1")
    presentation_rating = star_rating("2. Presentation Quality?", "q2")
    hands_on_rating = star_rating("3. Hands-on Session?", "q3")
    overall_rating = star_rating("4. Overall Experience?", "q4")

    suggestions = st.text_area("💬 Suggestions")

    submit = st.form_submit_button("🚀 Submit Feedback")

# ------------------ SAVE TO EXCEL ------------------ #

if submit:

    if name.strip() == "" or department.strip() == "" or college.strip() == "":
        st.warning("⚠️ Please fill all required fields!")
    else:

        data = {
            "Date": [datetime.now()],
            "Name": [name],
            "Department": [department],
            "College Name": [college],
            "Contact Number": [contact],
            "Email ID": [email],
            "Content Rating": [content_rating],
            "Presentation Rating": [presentation_rating],
            "Hands-on Rating": [hands_on_rating],
            "Overall Experience": [overall_rating],
            "Suggestions": [suggestions]
        }

        df = pd.DataFrame(data)

        file_name = "Workshop_Feedback.xlsx"

        if os.path.exists(file_name):
            existing_df = pd.read_excel(file_name)
            df = pd.concat([existing_df, df], ignore_index=True)

        df.to_excel(file_name, index=False)

        st.success("✅ Feedback Submitted Successfully!")
