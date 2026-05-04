import json
import streamlit as st
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import io
import requests

# -------------------------------
# Custom CSS for Green Buttons
# -------------------------------
st.markdown("""
    <style>
    div.stButton > button:first-child {
        background-color: #4CAF50; /* Green */
        color: white;
        border: none;
        padding: 10px 24px;
        text-align: center;
        text-decoration: none;
        display: inline-block;
        font-size: 16px;
        margin: 4px 2px;
        cursor: pointer;
        border-radius: 8px;
        transition-duration: 0.4s;
    }
    div.stButton > button:first-child:hover {
        background-color: #45a049; /* Darker green on hover */
        color: white;
    }
    </style>
""", unsafe_allow_html=True)

# -------------------------------
# Initialize session state safely
# -------------------------------
if "index" not in st.session_state:
    st.session_state.index = 0
    st.session_state.score = 0
    st.session_state.show_feedback = False
    st.session_state.last_correct = None
    st.session_state.mode = "Splash"
    st.session_state.paid_status = False

# -------------------------------
# Sidebar Navigation
# -------------------------------
st.sidebar.image("logo.png", width=200)  # replace with your logo file
st.sidebar.title("Smart7 Navigation")

BACKEND_URL = "https://sectional-sighing-moonshine.ngrok-free.dev"  # replace with your ngrok URL

# Update payment status from backend
try:
    response = requests.get(f"{BACKEND_URL}/payment-status")
    st.session_state.paid_status = response.json().get("paid", False)
except Exception:
    pass

# Mode selector
mode = st.sidebar.radio(
    "Select Mode:",
    ["Splash", "Demo Mode", "Full Mode", "Admin"],
    key="mode_selector"
)

# Difficulty selector
difficulty = st.sidebar.radio(
    "Select Difficulty:",
    ["Easy", "Medium", "Hard"],
    key="difficulty_selector"
)

# Topic selector
topic = st.sidebar.radio(
    "Select Topic:",
    ["Algebra", "Geometry", "Fractions"],
    key="topic_selector"
)

# Grade selector (Senior only)
grade = st.sidebar.radio(
    "Select Grade:",
    ["8", "9", "10", "11", "12"],
    key="grade_selector"
)


# -------------------------------
# Load questions dynamically by grade
# -------------------------------
grade_files = {
    "8": "questions/questions_grade8.json",
    "9": "questions/questions_grade9.json",
    "10": "questions/questions_grade10.json",
    "11": "questions/questions_grade11.json",
    "12": "questions/questions_grade12.json"
}

selected_file = grade_files.get(grade)


selected_file = grade_files.get(grade, "questions/questions_grade7.json")

try:
    with open(selected_file, "r", encoding="utf-8") as f:
        all_questions = json.load(f)
except FileNotFoundError:
    st.error(f"❌ Question file for Grade {grade} not found.")
    all_questions = []

# Apply difficulty/topic filters if fields exist in JSON
filtered_questions = [
    q for q in all_questions
    if (q.get("difficulty") == difficulty or "difficulty" not in q)
    and (q.get("topic") == topic or "topic" not in q)
]

# -------------------------------
# Mode Handling
# -------------------------------
if mode == "Splash":
    st.title("👋 Welcome to Smart7 Senior")
    st.markdown("""
    Smart7 Senior is a learning tool designed for **Grade 8–12 learners** to practice and master key maths concepts.

    ✨ **Features:**
    - Demo Mode: 10 free questions
    - Full Mode: Unlock all 100 questions with Yoco
    - Covers fractions, algebra, geometry, word problems, and probability
    - Instant feedback with clear explanations
    - Achievement certificate after completing all questions
    """)
    st.info("Select a mode from the sidebar to begin.")
    active_questions = []


elif mode == "Demo Mode":
    st.sidebar.info(f"🔓 Demo Mode: Free sample of 10 Grade {grade} questions.")
    active_questions = filtered_questions[:10]

elif mode == "Full Mode":
    st.sidebar.success("✅ Full Mode: Unlock all 100 questions across Grades 7–12.")
    if not st.session_state.paid_status:
        st.sidebar.warning("🔒 Please complete payment to unlock all questions.")
        st.sidebar.markdown("[💳 Pay with Yoco](https://pay.yoco.com/stocklinksa)")
        active_questions = filtered_questions[:10]  # restrict until paid
    else:
        st.success("Payment confirmed! 🎉 Full access unlocked.")
        active_questions = filtered_questions

elif mode == "Admin":
    st.sidebar.warning("⚙️ Admin Panel")
    st.write("Coming soon: question management and stats.")
    active_questions = []

# -------------------------------
# Quiz Loop (Optimized)
# -------------------------------
if active_questions and st.session_state.index < len(active_questions):
    q = active_questions[st.session_state.index]

    # Placeholder so only this section refreshes
    question_area = st.empty()
    with question_area.container():
        st.subheader(f"Question {st.session_state.index+1} of {len(active_questions)}")
        st.write(q["question"])

        # Options
        choice = st.radio(
            "Choose an answer:",
            q["options"],
            key=f"radio_{st.session_state.index}"
        )

        # Submit button
        if st.button("Submit", key=f"submit_{st.session_state.index}"):
            if choice == q["answer"]:
                st.session_state.last_correct = True
                st.session_state.score += 1
            else:
                st.session_state.last_correct = False
            st.session_state.show_feedback = True

        # Feedback
        if st.session_state.show_feedback:
            if st.session_state.last_correct:
                st.success("✅ Correct!")
            else:
                st.error(f"❌ Incorrect. {q.get('explanation','')}")

    # Navigation buttons
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        if st.button("Previous", key=f"prev_{st.session_state.index}") and st.session_state.index > 0:
            st.session_state.index -= 1
            st.session_state.show_feedback = False
    with col2:
        if st.button("Next", key=f"next_{st.session_state.index}") and st.session_state.index < len(active_questions) - 1:
            st.session_state.index += 1
            st.session_state.show_feedback = False
    with col3:
        if st.button("Back to Top", key="top_btn"):
            st.session_state.index = 0
            st.session_state.show_feedback = False
            st.rerun()  # full reset
    with col4:
        if st.button("Reset Quiz", key="reset_btn"):
            st.session_state.index = 0
            st.session_state.score = 0
            st.session_state.show_feedback = False
            st.rerun()  # full reset

elif active_questions and st.session_state.index >= len(active_questions):
    # End of quiz
    st.subheader("🎉 Summary")
    st.write(f"Score: {st.session_state.score}/{len(active_questions)}")
    percent = (st.session_state.score / len(active_questions)) * 100
    st.write(f"Percentage: {percent:.1f}%")

    if percent >= 80:
        st.success("🌟 Gold Achievement")
    elif percent >= 60:
        st.info("🥈 Silver Achievement")
    elif percent >= 40:
        st.warning("🥉 Bronze Achievement")
    else:
        st.error("💡 Keep practicing!")

    # --- PDF Certificate ---
    def create_certificate(name, score, total, percent):
        buffer = io.BytesIO()
        c = canvas.Canvas(buffer, pagesize=letter)
        width, height = letter

        # Decorative border
        c.setStrokeColorRGB(0, 0.5, 0)
        c.setLineWidth(4)
        c.rect(30, 30, width-60, height-60)

        # Title
        c.setFont("Helvetica-Bold", 24)
        c.drawCentredString(width/2, height-100, "Smart7 Achievement Certificate")

        # Subtitle
        c.setFont("Helvetica", 16)
        c.drawCentredString(width/2, height-140, "This certifies that")

        # Learner’s name
        c.setFont("Helvetica-Bold", 20)
        c.drawCentredString(width/2, height-180, name)

        # Body text
        c.setFont("Helvetica", 14)
        c.drawCentredString(width/2, height-220,
            f"has successfully completed all {total} Grade {grade} maths questions")
        c.drawCentredString(width/2, height-250,
            f"with a score of {score}/{total} ({percent:.1f}%).")

                # Footer
        c.setFont("Helvetica-Oblique", 12)
        c.drawCentredString(width/2, 100, "Date: May 2026")

        c.showPage()
        c.save()
        buffer.seek(0)
        return buffer

    # Ask learner’s name
    name = st.text_input("Enter your name for the certificate:")
    if name:
        pdf_buffer = create_certificate(name, st.session_state.score, len(active_questions), percent)
        st.download_button(
            label="📄 Download PDF Certificate",
            data=pdf_buffer,
            file_name="Smart7_Certificate.pdf",
            mime="application/pdf"
        )

    # Reset Quiz button on summary page
    if st.button("Reset Quiz", key="reset_btn_summary"):
        st.session_state.index = 0
        st.session_state.score = 0
        st.session_state.show_feedback = False
        st.rerun()
