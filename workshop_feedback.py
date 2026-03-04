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
st.image("workshop_poster.jpg", width="stretch")

st.title("⭐ Workshop Feedback Form")
st.subheader("Web App Development using Streamlit")
st.markdown("---")

# ---------------- STAR FUNCTION ----------------
def star_rating(label, key):

    st.markdown(f"<h4 style='margin-bottom:8px;'>{label}</h4>", unsafe_allow_html=True)

    if key not in st.session_state:
        st.session_state[key] = 0

    # Inject CSS once
    if "star_css_loaded" not in st.session_state:
        st.session_state.star_css_loaded = True
        st.markdown("""
        <style>
        /* Remove button style */
        div[data-testid="stButton"] > button {
            background: none !important;
            border: none !important;
            font-size: 42px !important;
            padding: 0px !important;
            transition: transform 0.2s ease, text-shadow 0.2s ease;
        }

        /* Hover animation */
        div[data-testid="stButton"] > button:hover {
            transform: scale(1.25);
            text-shadow: 0 0 12px rgba(255,215,0,0.9);
        }

        /* Filled star gradient gold */
        .filled-star {
            background: linear-gradient(45deg, #FFD700, #FFA500);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            text-shadow: 0 0 8px rgba(255,215,0,0.7);
        }

        /* Outline star visible in both themes */
        .empty-star {
            color: #555555 !important;
        }
        </style>
        """, unsafe_allow_html=True)

    cols = st.columns(5)

    for i in range(5):

        if i < st.session_state[key]:
            star = "★"
            star_class = "filled-star"
        else:
            star = "☆"
            star_class = "empty-star"

        if cols[i].button(star, key=f"{key}_{i}"):
            st.session_state[key] = i + 1

        # Apply styles based on whether it's filled or empty
        if star_class == "filled-star":
            style = """
                background: linear-gradient(45deg, #FFD700, #FFA500) !important;
                -webkit-background-clip: text !important;
                -webkit-text-fill-color: transparent !important;
                text-shadow: 0 0 8px rgba(255,215,0,0.7) !important;
            """
        else:
            style = "color: #555555 !important;"

        cols[i].markdown(
            f"""
            <style>
            button[key="{key}_{i}"] {{
                font-size: 42px !important;
                {style}
            }}
            </style>
            """,
            unsafe_allow_html=True
        )

    return st.session_state[key]
# ---------------- INPUTS ----------------
name = st.text_input("👤 Enter Your Name")
department = st.text_input("🏫 Department")
college = st.text_input("🎓 College Name")
contact = st.text_input("📱 Contact Number")
email = st.text_input("📧 Email ID")

st.markdown("## ⭐ Rate the Workshop")

content_rating = star_rating("Content Quality", "content")
presentation_rating = star_rating("Presentation & Explanation", "presentation")
hands_on_rating = star_rating("Hands-on Session", "hands_on")

overall_rating = st.radio(
    "Overall Experience",
    ["Excellent", "Very Good", "Good", "Average", "Poor"]
)

suggestions = st.text_area("Suggestions / Comments")

submit = st.button("🚀 Submit Feedback")

# ---------------- SAVE TO GOOGLE SHEETS ----------------
if submit:
    if name.strip() == "" or department.strip() == "" or college.strip() == "":
        st.warning("⚠️ Please fill all required fields!")
    else:
        try:
            # Connect to Google Sheets
            # Note: Requires setup in Streamlit Cloud Secrets
            conn = st.connection("gsheets", type=GSheetsConnection)
            
            # Prepare data row
            new_row = pd.DataFrame([{
                "Date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "Name": name,
                "Department": department,
                "College Name": college,
                "Contact Number": contact,
                "Email ID": email,
                "Content Rating": content_rating,
                "Presentation Rating": presentation_rating,
                "Hands-on Rating": hands_on_rating,
                "Overall Experience": overall_rating,
                "Suggestions": suggestions
            }])

            # Read existing data
            existing_data = conn.read(ttl=0)
            
            # Append and Update
            updated_df = pd.concat([existing_data, new_row], ignore_index=True)
            conn.update(data=updated_df)

            st.success("🎉 Thank You! Feedback recorded securely in the Cloud.")
            st.balloons()
        except Exception as e:
            st.error(f"❌ Cloud Storage Error: {e}")
            st.info("💡 Note: Deployment to Streamlit Cloud with Secrets is required for this feature.")
